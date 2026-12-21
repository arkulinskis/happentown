"""The morning run: collect -> read -> check -> send. The window (app.py) calls run(); so can a terminal:

    python -m morning.run                 everything, like the button        (from the tools folder, with the morning venv)
    python -m morning.run --dry           collect, read and check, but send nothing
    python -m morning.run --source avis --limit 3 --dry
    python -m morning.run --held          what is waiting for a decision
Run it as often as you like: a paper is only read once and only sent once. What fails is tried again next time.
"""
import argparse
import datetime as dt
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import base, checks, reader, site_api, sources
from .base import StepError, Store, settings
from .places import Places

FIRST_DAYS, MAX_DAYS = 10, 45
READERS = 3
PER_RUN = 60


class Report:
    def __init__(self):
        self.new = self.read = self.sent = self.findings = self.notices = self.empty = self.held = self.failed = self.left = 0
        self.problems = []


def since_day():
    """Ten days back, or further if the last complete run was longer ago (after a holiday)."""
    today = dt.date.today()
    back = today - dt.timedelta(days=FIRST_DAYS)
    last = settings().get("last_complete")
    if last:
        back = max(min(back, dt.date.fromisoformat(last) - dt.timedelta(days=3)), today - dt.timedelta(days=MAX_DAYS))
    return back.isoformat()


def collect(store, only, log, rep):
    for s in [x for x in sources.ALL if not only or x.id in only]:
        log("Looking at %s" % s.name)
        try:
            papers = s.list(store, since_day())
        except StepError as e:
            rep.problems.append("%s: %s" % (s.name, e))
            log("  Problem: %s" % e)
            continue
        except Exception as e:
            rep.problems.append("%s: the page isn't what this script expects (%s: %s)" % (s.name, type(e).__name__, e))
            log("  Problem: %s" % rep.problems[-1])
            continue
        fresh = [p for p in papers if store.get(p["key"]) is None]
        for p in fresh:
            store.add(p, "skipped" if p.get("skip") else "new", p.get("skip", ""))
        good = sum(not p.get("skip") for p in fresh)
        rep.new += good
        log("  %d new%s" % (good, ", %d left out (private or routine)" % (len(fresh) - good) if len(fresh) > good else ""))


def read_one(store, places, row):
    """One paper: text -> Claude -> checks -> the store. Returns (findings to publish, held)."""
    meta = row["meta"]
    text, pages = sources.BY_ID[meta["source"]].text(meta)
    title_en, items, note = reader.read(meta, text)
    good, dropped = [], 0
    for raw in items:
        d, doubts = checks.check(meta, text, raw)
        if d is None:
            dropped += 1
            continue
        spot = places.find(meta["city"], d["address"]) if d["address"] else None
        if spot:
            d["lat"], d["lng"] = round(spot[0], 6), round(spot[1], 6)
        d["doubts"] = doubts
        good.append(d)
    meta = dict(meta, title_en=title_en, pages=pages)
    meta.pop("text", None)
    held = [d for d in good if d["doubts"]]
    sure = [d for d in good if not d["doubts"]]
    if sure and held:  # the sure ones go out now; the doubtful ones wait on their own row of the same paper
        store.add(dict(meta, key=row["key"] + "#held"), "held")
        store.update(row["key"] + "#held", meta=meta, findings=held)
    state = "ready" if sure else "held" if held else "empty"
    store.update(row["key"], state=state, meta=meta, findings=sure or held, tries=0,
                 reason=note or ("%d left out" % dropped if dropped else ""))
    return sure, held


def send_one(store, key, row):
    r = site_api.send(key, row["meta"], [{k: v for k, v in d.items() if k != "doubts"} for d in row["findings"]])
    store.update(row["key"], state="sent", reason="", tries=0)
    return r


def run(only=None, limit=PER_RUN, dry=False, log=print, progress=lambda done, total: None, stop=None, store=None):
    stop, store, rep = stop or threading.Event(), store or Store(), Report()
    key = settings().get("key", "")
    if not dry:
        site_api.ping(key)  # find out now, not after the reading
        log("Connected to the website")
    collect(store, only, log, rep)
    places = Places()
    places.ready(log)
    todo = [r for r in store.waiting("new") if not only or r["source"] in only]
    rep.left = max(0, len(todo) - limit)
    todo = todo[:limit]
    if todo:
        log("Claude is reading %d paper%s" % (len(todo), "" if len(todo) == 1 else "s"))

    def deliver(row):
        try:
            r = send_one(store, key, row)
        except StepError as e:
            store.failed(row["key"], str(e))
            rep.problems.append("Not sent: %s (%s)" % (row["title"][:70], e))
            return
        rep.sent += 1
        rep.findings += r["findings"]
        rep.notices += r["notices"]

    if not dry:
        for row in store.waiting("ready"):  # left over from a run that was cut off
            deliver(row)
    limit_hit = None
    with ThreadPoolExecutor(READERS) as pool:
        def guarded(row):
            if stop.is_set():
                return None
            return read_one(store, places, row)
        jobs = {pool.submit(guarded, r): r for r in todo}
        for n, job in enumerate(as_completed(jobs), 1):
            row = jobs[job]
            progress(n, len(todo))
            try:
                got = job.result()
            except reader.LimitReached as e:
                limit_hit = limit_hit or str(e)
                stop.set()
                continue
            except Exception as e:
                why = str(e) if isinstance(e, StepError) else "%s: %s" % (type(e).__name__, e)
                store.failed(row["key"], why)
                rep.failed += 1
                rep.problems.append("Not read: %s (%s)" % (row["title"][:70], why))
                log("  ! %s: %s" % (row["title"][:70], why))
                continue
            if got is None:
                rep.left += 1
                continue
            good, held = got
            rep.read += 1
            if held:
                rep.held += 1
                log("  ? %s: %d waiting for you" % (row["title"][:70], len(held)))
            elif not good:
                rep.empty += 1
                log("  - %s: nothing for the neighbours" % row["title"][:70])
            if good:
                log("  + %s: %d" % (row["title"][:70], len(good)))
                if not dry:
                    deliver(store.get(row["key"]))
    if limit_hit:
        rep.problems.append(limit_hit)
    if store.stuck():
        rep.problems.append("%d papers failed four times and are no longer tried" % store.stuck())
    if not dry and not only and not rep.problems and not rep.left:
        base.save_settings(last_complete=dt.date.today().isoformat())
    base.save_settings(last_run=base.now())
    return rep


def summary(rep, dry=False):
    lines = ["%d new papers found, %d read." % (rep.new, rep.read)]
    if not dry:
        lines.append("%d papers published with %d findings; %d notices for your members." % (rep.sent, rep.findings, rep.notices))
    lines.append("%d had nothing for the neighbours. %d have something waiting for your decision." % (rep.empty, rep.held))
    if rep.left:
        lines.append("%d papers are left for the next run." % rep.left)
    return lines + ["Problem: " + p for p in rep.problems]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--source", action="append", choices=list(sources.BY_ID))
    ap.add_argument("--limit", type=int, default=PER_RUN)
    ap.add_argument("--held", action="store_true")
    a = ap.parse_args()
    if a.held:
        for r in Store().waiting("held"):
            print(r["title"], *["\n   %s: %s" % (d["title"], "; ".join(d["doubts"])) for d in r["findings"] if d["doubts"]])
        return 0
    try:
        rep = run(a.source, a.limit, a.dry)
    except StepError as e:
        print("Stopped: %s" % e)
        return 1
    print("\n" + "\n".join(summary(rep, a.dry)))
    return 1 if rep.problems else 0


if __name__ == "__main__":
    sys.exit(main())
