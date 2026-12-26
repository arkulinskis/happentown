"""Report a misreading, and the corrections the public can see.

report_misreading is one tap, open to anyone, and stores no name, email or account. The clerk reviews each report. A change goes through
correct_finding, which keeps the old and the new wording in `corrections` and shows both on the case and on #corrections.
When the old wording named a private person it is not kept or shown: only the fact that something was changed.
Reports and corrections use the finding's ref, so they survive a reload of the demo.
"""
import datetime as dt
import re
from typing import Any

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G

WHAT = {"summary": "The summary is wrong", "date": "A date is wrong", "place": "The place is wrong", "status": "The status is wrong",
        "private": "It names a private person", "other": "Something else"}
FIELDS = {"title": ("Title", 160), "summary": ("Summary", 1200), "action": ("What you can do", 600), "address": ("Address", 160),
          "contact": ("Who to write to", 160), "status": ("Status", 20), "topic": ("Topic", 20), "deadline": ("Comments close", 10),
          "hearing": ("Hearing", 10)}


@anvil.server.callable
def report_misreading(finding_id, what):
    """One tap. Returns the report's id so the same visitor can add a line to it."""
    from . import Record as R
    f = R.find_case(finding_id)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    if what not in WHAT:
        return C.fail("Pick what is wrong.")
    if C.rate_limited("misreading", 12, 3600):
        return C.fail("That's a lot of reports in one hour. Please try again later.")
    r = app_tables.misreadings.add_row(ref=f["ref"], what=what, detail="", status="new", created=C.now(), note="")
    session: Any = anvil.server.session
    session["misreadings"] = (list(session.get("misreadings") or []) + [r.get_id()])[-20:]
    return C.ok(report=r.get_id())


@anvil.server.callable
def add_report_detail(report_id, detail):
    if report_id not in (anvil.server.session.get("misreadings") or []):
        return C.fail("This report can't be changed any more. Send a new one.")
    r = C.row_by_id(app_tables.misreadings, report_id)
    if r is None:
        return C.fail("This report can't be changed any more. Send a new one.")
    r["detail"] = C.text(detail, 1000, multiline=True)
    return C.ok()


def correction_dict(c):
    return {"ref": c["ref"], "field": FIELDS.get(c["field"], ("A private person's name", 0))[0], "old": c["old"] or "", "new": c["new"] or "",
            "hidden": bool(c["hidden"]), "reason": c["reason"] or "", "date": C.iso(c["created"].date()) if c["created"] else "",
            "title": c["title"] or "", "demo": bool(c["is_demo"])}


def for_ref(ref):
    return [correction_dict(c) for c in app_tables.corrections.search(tables.order_by("created", ascending=False), ref=ref)]


@anvil.server.callable
def get_corrections():
    """Every correction, newest first: the clerk's mistakes are public."""
    rows = list(app_tables.corrections.search(tables.order_by("created", ascending=False)))
    return {"items": [correction_dict(c) for c in rows[:200]], "total": len(rows)}


@anvil.server.callable(require_user=True)
def list_misreadings(status="new"):
    C.require_admin()
    rows = [r for r in app_tables.misreadings.search(tables.order_by("created", ascending=False)) if status == "all" or r["status"] == status]
    out = []
    for r in rows[:200]:
        f = app_tables.findings.get(ref=r["ref"])
        out.append({"id": r.get_id(), "ref": r["ref"], "what": WHAT.get(r["what"], r["what"]), "private": r["what"] == "private",
                    "detail": r["detail"] or "", "status": r["status"], "note": r["note"] or "", "created": C.iso(r["created"]),
                    "title": f["title"] if f is not None else "This case left the record", "gone": f is None})
    out.sort(key=lambda x: not x["private"])  # a private person's name comes first
    return {"items": out, "open": len(app_tables.misreadings.search(status="new"))}


@anvil.server.callable(require_user=True)
def close_misreading(report_id, note=""):
    """Reviewed, nothing to change."""
    C.require_admin()
    r = C.row_by_id(app_tables.misreadings, report_id)
    if r is None:
        return C.fail("That report is gone.")
    r.update(status="kept", note=C.text(note, 300))
    return C.ok()


@anvil.server.callable(require_user=True)
def get_for_correction(ref):
    """The editable fields of one finding, with the original passage beside them."""
    C.require_admin()
    from . import Record as R
    f = R.find_case(ref)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    values = {k: (C.iso(f[k]) or "") for k in FIELDS}
    return C.ok(ref=f["ref"], values=values, excerpt=f["excerpt"] or "", hit=f["hit"] or "",
                statuses=[[v, k] for k, v in G.STATUS_LABEL.items()], topics=[[v, k] for k, v in G.TOPICS])


@anvil.server.callable(require_user=True)
@tables.in_transaction
def correct_finding(ref, changes, reason="", hide_old=False, report_id=None):
    """Change a finding and publish what changed. changes: {field: new value}; the quoted passage itself can't be edited."""
    C.require_admin()
    from . import Docket, Record as R
    f = R.find_case(ref)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    changes = changes if isinstance(changes, dict) else {}
    todo = {}
    for k, v in changes.items():
        if k not in FIELDS:
            return C.fail("That field can't be changed here.")
        new = C.text(v, FIELDS[k][1], multiline=k == "summary")
        if k in ("deadline", "hearing"):
            try:
                new = dt.date.fromisoformat(new) if new else None
            except ValueError:
                return C.fail("Dates look like 2027-01-15.")
        elif k == "status" and new not in G.STATUS_LABEL or k == "topic" and new not in G.TOPIC_LABEL:
            return C.fail("Pick one from the list.")
        elif k == "title" and len(new) < 5:
            return C.fail("The title is too short.")
        if new != (f[k] if k in ("deadline", "hearing") else (f[k] or "")):
            todo[k] = new
    if not todo:
        return C.fail("Nothing was changed.")

    def words(k, v):
        if k == "status":
            return G.STATUS_LABEL.get(v, v or "")
        if k == "topic":
            return G.TOPIC_LABEL.get(v, v or "")
        return C.iso(v) or ""
    old_ones = {k: words(k, f[k]) for k in todo}
    if "address" in todo:  # the pin follows the address; an unknown street loses its pin rather than keeping a wrong one
        p = G.find_place(f["city"], todo["address"])
        f.update(lat=p["lat"] if p else None, lng=p["lng"] if p else None, borough=(p["borough"] if p else "") or f["borough"])
    f.update(**todo)
    f["search"] = R.search_text(f)
    for k, v in todo.items():
        app_tables.corrections.add_row(ref=f["ref"], title=f["title"], field=k, old="" if hide_old else old_ones[k], new=words(k, v),
                                       hidden=bool(hide_old), reason=C.text(reason, 300), created=C.now(), is_demo=bool(f["is_demo"]))
    if hide_old:  # earlier corrections of the same case may repeat the name
        for c in app_tables.corrections.search(ref=f["ref"]):
            if c["field"] in todo:
                c.update(old="", new="" if c["new"] == old_ones[c["field"]] else c["new"], hidden=True)
            c["title"] = f["title"]
    if report_id:
        r = C.row_by_id(app_tables.misreadings, report_id)
        if r is not None:
            r.update(status="fixed", note=C.text(reason, 300))
    Docket.rematch_finding(f)
    return C.ok(changed=len(todo))


NAME_GONE = "[name removed]"


@anvil.server.callable(require_user=True)
@tables.in_transaction
def remove_name(ref, name, reason="", report_id=None):
    """Take a private person's name out of the whole paper: every finding of it, the quoted passages, the paper's text and old corrections.
    The public sees that a name was taken out, never which one."""
    C.require_admin()
    from . import Record as R
    f = R.find_case(ref)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    name = C.text(name, 80)
    if len(name) < 4 or not re.search(r"[^\W\d_]{2}", name):
        return C.fail("Type the name as the paper prints it.")
    find = re.compile(r"(?<!\w)%s(?!\w)" % r"\s+".join(re.escape(w) for w in name.split()), re.IGNORECASE)
    n = 0

    def clean(row, cols):
        nonlocal n
        new = {}
        for k in cols:
            if isinstance(row[k], str):
                text, hits = find.subn(NAME_GONE, row[k])
                if hits:
                    new[k], n = text, n + hits
        if new:
            row.update(**new)
        return bool(new)
    paper = f["paper"]
    clean(paper, ("title", "title_en", "text"))
    for o in app_tables.findings.search(paper=paper):
        changed = clean(o, ("title", "summary", "excerpt", "hit", "action", "contact", "address"))
        facts = [[find.sub(NAME_GONE, str(a)), find.sub(NAME_GONE, str(b))] for a, b in (o["facts"] or [])]
        if facts != [[str(a), str(b)] for a, b in (o["facts"] or [])]:
            o["facts"], changed, n = facts, True, n + 1
        if changed:
            o["search"] = R.search_text(o)
        for c in app_tables.corrections.search(ref=o["ref"]):
            clean(c, ("title", "old", "new", "reason"))
        for r in app_tables.misreadings.search(ref=o["ref"]):
            clean(r, ("detail", "note"))
    if not n:
        return C.fail("That name isn't in this paper or its cases. Type it as the paper prints it.")
    app_tables.corrections.add_row(ref=f["ref"], title=f["title"], field="name", old="", new="A name was taken out of the passage and the paper.",
                                   hidden=True, reason=find.sub(NAME_GONE, C.text(reason, 300)), created=C.now(), is_demo=bool(f["is_demo"]))
    if report_id:
        r = C.row_by_id(app_tables.misreadings, report_id)
        if r is not None:
            r.update(status="fixed", note="A name was taken out.")
    return C.ok(removed=n)
