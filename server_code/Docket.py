"""Your docket: the notices (findings that reach one of your watches), and the matching that makes them.

match_watch(w)    re-judges every finding in the watch's city against it (keeps read / saved / notes)
match_finding(f)  judges a newly published finding against every active watch in its city
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G
from . import Record as R
from . import DemoData

FILTERS = ["all", "affects", "look", "record", "unread", "saved"]


def match_watch(w):
    """Notices for one watch, rebuilt. Returns how many findings reach it."""
    old = {}
    for n in app_tables.notices.search(watch=w):
        f = n["finding"]
        if f is not None:
            old[f.get_id()] = (bool(n["read"]), bool(n["saved"]), n["note"] or "")
        n.delete()
    if w["active"] is False:
        return 0
    count = 0
    for f in app_tables.findings.search(city=w["city"]):
        level, reasons, d = G.judge(w, f)
        if not level:
            continue
        read, saved, note = old.get(f.get_id(), (False, False, ""))
        app_tables.notices.add_row(user=w["user"], watch=w, finding=f, level=level, reasons=reasons,
                                   distance=None if d is None else round(d), read=read, saved=saved, note=note,
                                   created=C.now(), is_demo=bool(w["is_demo"] or f["is_demo"]))
        count += 1
    return count


def match_finding(f):
    count = 0
    for w in app_tables.watches.search(city=f["city"]):
        if w["active"] is False or w["user"] is None:
            continue
        level, reasons, d = G.judge(w, f)
        if level:
            app_tables.notices.add_row(user=w["user"], watch=w, finding=f, level=level, reasons=reasons,
                                       distance=None if d is None else round(d), read=False, saved=False, note="",
                                       created=C.now(), is_demo=bool(w["is_demo"] or f["is_demo"]))
            count += 1
    return count


def rematch_finding(f):
    """Judge one changed finding again for everybody; read / saved / notes stay."""
    keep = {}
    for n in app_tables.notices.search(finding=f):
        if n["watch"] is not None:
            keep[n["watch"].get_id()] = (bool(n["read"]), bool(n["saved"]), n["note"] or "")
        n.delete()
    match_finding(f)
    for n in app_tables.notices.search(finding=f):
        flags = keep.get(n["watch"].get_id()) if n["watch"] is not None else None
        if flags:
            n.update(read=flags[0], saved=flags[1], note=flags[2])


def notice_dict(n):
    f = n["finding"]
    w = n["watch"]
    b = R.finding_brief(f)
    b.update({"notice_id": n.get_id(), "finding_id": b["id"], "level": n["level"],
              "level_label": G.LEVEL_LABEL.get(n["level"], ""), "read": bool(n["read"]), "saved": bool(n["saved"]),
              "note": n["note"] or "", "watch_name": w["name"] if w else "",
              "distance_text": G.distance_text(n["distance"]) if n["distance"] is not None else "",
              "reason": (list(n["reasons"] or []) or [""])[0]})
    b["key"] = b["notice_id"]
    return b


def _best_per_finding(rows):
    """One notice per finding (the most serious, if two of your watches see it)."""
    best = {}
    for n in rows:
        f = n["finding"]
        if f is None:
            continue
        k = f.get_id()
        if k not in best or G.LEVEL_RANK.get(n["level"], 9) < G.LEVEL_RANK.get(best[k]["level"], 9):
            best[k] = n
    return list(best.values())


@anvil.server.callable(require_user=True)
def get_docket(which="all"):
    """The signed-in person's docket: notices newest first, counts per filter, the next hearings, their watches."""
    DemoData.ensure_loaded()
    me = C.require_user()
    which = which if which in FILTERS else "all"
    rows = _best_per_finding(app_tables.notices.search(user=me))
    counts = {k: 0 for k in FILTERS}
    for n in rows:
        counts["all"] += 1
        counts[n["level"]] = counts.get(n["level"], 0) + 1
        if not n["read"]:
            counts["unread"] += 1
        if n["saved"]:
            counts["saved"] += 1
    if which in ("affects", "look", "record"):
        rows = [n for n in rows if n["level"] == which]
    elif which == "unread":
        rows = [n for n in rows if not n["read"]]
    elif which == "saved":
        rows = [n for n in rows if n["saved"]]
    rows.sort(key=lambda n: (C.iso(n["finding"]["published"]) or "", -G.LEVEL_RANK.get(n["level"], 9)), reverse=True)
    items = [notice_dict(n) for n in rows[:150]]
    soon: list = []
    for n in _best_per_finding(app_tables.notices.search(user=me)):
        f = n["finding"]
        for kind, d in (("deadline", f["deadline"]), ("hearing", f["hearing"])):
            days = R.days_until(d)
            if days is not None and 0 <= days <= 60:
                soon.append({"kind": kind, "label": "Comments close" if kind == "deadline" else "Hearing",
                             "date": C.iso(d), "days": days, "finding_id": f.get_id(), "title": f["title"],
                             "ref": f["ref"], "address": f["address"] or "", "city_label": G.CITIES.get(f["city"], ""),
                             "topic_label": G.TOPIC_LABEL.get(f["topic"], ""), "body": "", "contact": "",
                             "demo": bool(f["is_demo"]), "source": None, "line": "",
                             "key": "%s-%s" % (kind, f.get_id())})
    soon.sort(key=lambda e: e["date"])
    watches = [w for w in app_tables.watches.search(user=me)]
    papers = list(app_tables.papers.search(tables.order_by("published", ascending=False)))
    papers = [p for p in papers if not p["is_demo"]]   # the counts are about real papers only
    week = [p for p in papers if p["published"] is not None and (R.today() - p["published"]).days <= 7]
    from . import Follow
    return {"which": which, "news": Follow.news_for(me), "items": items, "counts": counts, "soon": soon[:5],
            "watches": len(watches), "active_watches": len([w for w in watches if w["active"] is not False]),
            "week_pages": sum(int(p["pages"] or 0) for p in week), "week_papers": len(week),
            "total_pages": sum(int(p["pages"] or 0) for p in papers)}


def _own_notice(notice_id):
    me = C.require_user()
    n = C.row_by_id(app_tables.notices, notice_id)
    if n is None or n["user"] != me:
        return None
    return n


def _siblings(n):
    """Every notice of this person on the same finding (two watches can see one case): flags move together."""
    return [x for x in app_tables.notices.search(user=n["user"], finding=n["finding"])]


@anvil.server.callable(require_user=True)
def set_read(notice_id, flag=True):
    n = _own_notice(notice_id)
    if n is None:
        return C.fail("That notice isn't on your docket.")
    for x in _siblings(n):
        x["read"] = bool(flag)
    return C.ok()


@anvil.server.callable(require_user=True)
def set_saved(notice_id, flag=True):
    n = _own_notice(notice_id)
    if n is None:
        return C.fail("That notice isn't on your docket.")
    for x in _siblings(n):
        x["saved"] = bool(flag)
    return C.ok(saved=bool(flag))


@anvil.server.callable(require_user=True)
def set_note(notice_id, note):
    n = _own_notice(notice_id)
    if n is None:
        return C.fail("That notice isn't on your docket.")
    note = C.text(note, 2000, multiline=True)
    for x in _siblings(n):
        x["note"] = note
    return C.ok(note=note)


@anvil.server.callable(require_user=True)
def mark_all_read():
    me = C.require_user()
    count = 0
    for n in app_tables.notices.search(user=me, read=False):
        n["read"] = True
        count += 1
    return C.ok(count=count)
