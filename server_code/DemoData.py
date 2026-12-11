"""Demo content, so the record is never empty: 10 fictional council papers (Montréal in French, Riga in Latvian) and
their findings on real streets, from demo_content.py. Loaded the first time anyone opens the app (ensure_loaded),
removed or reloaded from Admin -> Demo data. Removing it is remembered: it doesn't come back by itself.

Dates are stored relative to the day the demo is loaded (days_ago / deadline_in_days), and get_* callables top it up:
when the demo is more than 7 days old it reloads, so hearings and deadlines stay in the future.
The street gazetteer (places) is reference data, not demo: ensure_places() keeps it whatever happens to the demo.
Every demo row is flagged is_demo=True, so remove() deletes exactly what load() added (and people's notices on it).
"""
import datetime as dt

from anvil.tables import app_tables

from . import common as C
from . import Gazette as G

DEMO_TABLES = ["notices", "findings", "papers"]  # children before parents
PLACES_VERSION = 3
FICTIONAL = {"fr": " (exemple fictif)", "lv": " (izdomāts piemērs)", "en": " (fictional example)"}


def state():
    return C.get_setting("demo", "never")  # "never" | "loaded" | "removed"


def ensure_places():
    from . import demo_content
    if C.get_setting("places_v", 0) == PLACES_VERSION and len(app_tables.places.search()) == len(demo_content.PLACES):
        return
    for r in app_tables.places.search():
        r.delete()
    for city, name, lat, lng, borough in demo_content.PLACES:
        app_tables.places.add_row(city=city, name=name, key=G.fold(name), lat=lat, lng=lng, borough=borough)
    C.set_setting("places_v", PLACES_VERSION)


def ensure_loaded():
    """Call from the app's main data callables: loads the demo once (and keeps its dates fresh), unless removed."""
    ensure_places()
    s = state()
    if s == "never":
        load()
    elif s == "loaded":
        at = C.get_setting("demo_at")
        if at:
            try:
                age = (C.now().date() - dt.date.fromisoformat(at)).days
            except ValueError:
                age = 99
            if age >= 7:
                load()


def load():
    from . import demo_content
    from . import Reader, Docket
    ensure_places()
    keep = _people_flags()
    remove(remember=False)
    today = C.now().date()
    papers = {}
    for p in demo_content.PAPERS:
        papers[p["key"]] = app_tables.papers.add_row(
            city=p["city"], body=p["body"], kind=p["kind"], title=str(p["title"]) + FICTIONAL.get(str(p.get("lang")), ""),
            title_en=str(p.get("title_en") or p["title"]) + " (fictional example)",
            published=today - dt.timedelta(days=int(p["days_ago"])), pages=int(p["pages"]), source_url="",
            lang=p.get("lang", ""), text=p["text"], reader="demo", findings_count=0, created=C.now(),
            key=p["key"], is_demo=True)
    for f in demo_content.FINDINGS:
        paper = papers[f["paper"]]
        d = dict(f)
        d["hearing"] = None if f.get("hearing_in_days") is None else today + dt.timedelta(days=int(f["hearing_in_days"]))
        d["deadline"] = None if f.get("deadline_in_days") is None else today + dt.timedelta(days=int(f["deadline_in_days"]))
        Reader.add_finding(paper, d, is_demo=True)
        paper["findings_count"] = (paper["findings_count"] or 0) + 1
    C.set_setting("demo", "loaded")
    C.set_setting("demo_at", today.isoformat())
    for w in app_tables.watches.search():  # everyone's watches see the (re)loaded record
        Docket.match_watch(w)
    _restore_flags(keep)
    return counts()


def _people_flags():
    """Read / saved / notes people left on demo findings, by ref, so a refresh of the demo keeps them."""
    out = []
    for n in app_tables.notices.search():
        f = n["finding"]
        if f is not None and f["is_demo"] and (n["read"] or n["saved"] or n["note"]):
            out.append((n["user"], f["ref"], bool(n["read"]), bool(n["saved"]), n["note"] or ""))
    return out


def _restore_flags(keep):
    for user, ref, read, saved, note in keep:
        f = app_tables.findings.get(ref=ref)
        if f is None or user is None:
            continue
        for n in app_tables.notices.search(user=user, finding=f):
            n.update(read=read, saved=saved, note=note)


def remove(remember=True):
    for f in app_tables.findings.search(is_demo=True):
        for n in app_tables.notices.search(finding=f):
            n.delete()
    for name in DEMO_TABLES:
        for r in getattr(app_tables, name).search(is_demo=True):
            r.delete()
    for u in app_tables.users.search(is_demo=True):
        u.delete()
    if remember:
        C.set_setting("demo", "removed")
    return counts()


def counts():
    out = {"users": len(app_tables.users.search(is_demo=True))}
    for name in DEMO_TABLES:
        out[name] = len(getattr(app_tables, name).search(is_demo=True))
    return out
