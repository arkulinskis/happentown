"""What happened next: one file followed from request to decision, across council papers.

Two papers belong to the same file for certain only when both print the same official file number (Sources.file_numbers).
The same address in another paper is shown as "may be the same file" and never changes the outcome line.
A missing outcome is "No decision found yet": the record can't know what it hasn't read.

    trail(f, rows)        the steps + the outcome line for one finding (rows: the city's findings, to search once)
    follow_case           "Tell me what happens next": a row in follows, keyed by the finding's ref (refs survive a demo reload)
    news_for(user)        followed files with a paper the person hasn't seen yet (shown on the docket)
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G
from . import Sources as S

MAX_FOLLOWS = 200
BUILDING = ("permits", "zoning", "heritage", "housing")  # one building file can be read under any of these


def _step(o, certain, why, here):
    p = o["paper"]
    return {"id": o.get_id(), "ref": o["ref"] or "", "date": C.iso(o["published"]), "status": o["status"] or "",
            "status_label": G.STATUS_LABEL.get(o["status"], o["status"] or ""), "title": o["title"] or "",
            "certain": certain, "why": why, "here": here, "source": S.source_of(o, p), "demo": bool(o["is_demo"])}


def _alike(a, b):
    """Roadworks in front of a door are not the café's terrace file, even with the same address."""
    return a == b or a in BUILDING and b in BUILDING


def trail(f, rows=None):
    rows = list(app_tables.findings.search(city=f["city"])) if rows is None else rows
    numbers = S.file_numbers(f)
    key = S.address_key(f)
    steps, maybe = [_step(f, True, "", True)], []
    decided = [f] if f["status"] in S.DECIDED else []
    for o in rows:
        if o == f or bool(o["is_demo"]) != bool(f["is_demo"]):  # a fictional paper never joins a real file
            continue
        same = next((n for n in S.file_numbers(o) if n in numbers), None)
        if same:
            line = S.number_sentence(o, same)
            steps.append(_step(o, True, "Both papers print file number %s" % same, False))
            steps[-1]["number_line"] = line
            if o["status"] in S.DECIDED:
                decided.append(o)
        elif key and o["paper"] != f["paper"] and S.address_key(o) == key and _alike(o["topic"], f["topic"]):
            maybe.append(_step(o, False, "Same address in another paper", False))
    steps.sort(key=lambda s: (s["date"] or "", s["status"] in S.DECIDED))
    maybe.sort(key=lambda s: s["date"] or "")
    last = max(decided, key=lambda o: C.iso(o["published"]) or "") if decided else None
    if last is not None:
        outcome = "%s, says the paper of %s." % (G.STATUS_LABEL[last["status"]], long_day(last["published"]))
    elif f["status"] == "scheduled":
        outcome = "The paper gives it as scheduled. Nothing newer found in the record."
    else:
        outcome = "No decision found yet."
    return {"steps": steps, "maybe": maybe[:4], "numbers": numbers, "outcome": outcome, "decided": last is not None,
            "outcome_ref": last["ref"] if last is not None else ""}


def long_day(d):
    if d is None:
        return "an unknown date"
    names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    return "%d %s %d" % (d.day, names[d.month - 1], d.year)


def is_following(user, ref):
    return user is not None and len(app_tables.follows.search(user=user, ref=ref)) > 0


@anvil.server.callable(require_user=True)
@tables.in_transaction
def follow_case(finding_id, on=True):
    from . import Record as R
    me = C.require_user()
    f = R.find_case(finding_id)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    mine = list(app_tables.follows.search(user=me, ref=f["ref"]))
    if not on:
        for r in mine:
            r.delete()
        return C.ok(following=False)
    if not mine:
        if len(app_tables.follows.search(user=me)) >= MAX_FOLLOWS:
            return C.fail("You follow %d files already. Stop following one first." % MAX_FOLLOWS)
        t = trail(f)
        app_tables.follows.add_row(user=me, city=f["city"], ref=f["ref"], created=C.now(), seen=[s["ref"] for s in t["steps"]])
    return C.ok(following=True)


def _followed(me):
    by_city = {}
    out = []
    for r in app_tables.follows.search(tables.order_by("created", ascending=False), user=me):
        f = app_tables.findings.get(ref=r["ref"])
        if f is None:
            out.append((r, None, None, []))
            continue
        if r["city"] not in by_city:
            by_city[r["city"]] = list(app_tables.findings.search(city=r["city"]))
        t = trail(f, by_city[r["city"]])
        seen = set(r["seen"] or [])
        out.append((r, f, t, [s for s in t["steps"] if s["ref"] not in seen]))
    return out


def _item(r, f, t, new):
    if f is None:
        return {"ref": r["ref"], "id": r["ref"], "title": "This case left the record", "where": "", "outcome": "The clerk removed its paper.",
                "decided": False, "new": 0, "steps": [], "demo": False, "gone": True}
    return {"ref": f["ref"], "id": f.get_id(), "title": f["title"] or "", "where": f["address"] or f["borough"] or "",
            "outcome": t["outcome"], "decided": t["decided"], "new": len(new), "steps": t["steps"], "demo": bool(f["is_demo"]),
            "gone": False, "maybe": len(t["maybe"])}


def news_for(user):
    return [_item(*x) for x in _followed(user) if x[3]]


@anvil.server.callable(require_user=True)
def list_follows():
    me = C.require_user()
    return {"files": [_item(*x) for x in _followed(me)]}


@anvil.server.callable(require_user=True)
@tables.in_transaction
def see_follow(ref):
    """The person has seen what arrived in this file."""
    me = C.require_user()
    for r in app_tables.follows.search(user=me, ref=C.text(ref, 40)):
        f = app_tables.findings.get(ref=r["ref"])
        if f is not None:
            r["seen"] = [s["ref"] for s in trail(f)["steps"]]
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def unfollow(ref):
    me = C.require_user()
    for r in app_tables.follows.search(user=me, ref=C.text(ref, 40)):
        r.delete()
    return C.ok()
