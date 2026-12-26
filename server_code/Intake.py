"""The upload door for the morning run (tools/morning on the owner's PC): it can add papers to the record, nothing else.

An admin makes the key at the Clerk's desk (intake_key_create). Only its SHA-256 is stored; the key is shown once.
    GET  /_/api/intake/ping    is the key good? -> {"ok": true, "papers": n}
    POST /_/api/intake/paper   {"paper": {...}, "findings": [...]} -> {"ok": true, "findings": n, "notices": n}
Both need the header X-Intake-Key. Sending twice is safe: papers["key"] identifies the paper and a finding's title identifies
it within the paper, so long papers arrive in batches and an upload that was cut off is simply sent again.
"""
import datetime as dt
import hashlib
import hmac
import json
import secrets
import typing

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Docket
from . import Gazette as G
from . import Reader

MAX_FINDINGS = 60


def _hash(key):
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def _key_ok():
    headers = {str(k).lower(): str(v) for k, v in (getattr(anvil.server.request, "headers", None) or {}).items()}
    got = headers.get("x-intake-key", "").strip()
    saved = C.get_setting("intake_key") or {}
    want = saved.get("hash", "") if isinstance(saved, dict) else ""
    return bool(got and want) and hmac.compare_digest(_hash(got), want)


def _reply(status, data):
    resp = anvil.server.HttpResponse(status, json.dumps(data))
    resp.headers["Content-Type"] = "application/json"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _body():
    data = typing.cast(typing.Any, anvil.server.request).body_json
    if hasattr(data, "__call__"):  # the test mock has a method where Anvil has an attribute
        data = data()
    return data if isinstance(data, dict) else {}


def _nearest_borough(city, lat, lng):
    best, dist = "", 700.0
    for p in app_tables.places.search(city=city):
        d = G.distance_m(lat, lng, p["lat"], p["lng"])
        if d is not None and d < dist:
            best, dist = p["borough"] or "", d
    return best


def _finding(city, d):
    """One uploaded finding, cleaned. A point outside the city is dropped rather than shown in the wrong place."""
    d = dict(d)
    if not (isinstance(d.get("lat"), (int, float)) and isinstance(d.get("lng"), (int, float))
            and G.in_city(city, d["lat"], d["lng"])):
        d["lat"] = d["lng"] = None
    if not d.get("borough") and d["lat"] is not None:
        d["borough"] = _nearest_borough(city, d["lat"], d["lng"])
    d["facts"] = [f for f in (d.get("facts") or []) if isinstance(f, (list, tuple)) and len(f) == 2]
    d.pop("ref", None)
    return d


def receive(data):
    """Enter one paper with its findings. Returns (HTTP status, reply)."""
    meta = data.get("paper")
    if not isinstance(meta, dict):
        return 400, C.fail("The paper is missing.")
    key = C.text(meta.get("key"), 200)
    if len(key) < 5:
        return 400, C.fail("The paper needs its key.")
    m, err = Reader._meta(meta)
    if m is None:
        return 400, C.fail(err)
    found = data.get("findings")
    if not isinstance(found, list) or not 1 <= len(found) <= MAX_FINDINGS or not all(isinstance(d, dict) for d in found):
        return 400, C.fail("Send between 1 and %d findings." % MAX_FINDINGS)
    for d in found:
        if len(C.text(d.get("title"))) < 5 or d.get("topic") not in G.TOPIC_LABEL or d.get("status") not in G.STATUS_LABEL:
            return 400, C.fail("Every finding needs a title, a known topic and a known status.")
    p = app_tables.papers.get(key=key)
    first = p is None
    if p is None:
        p = app_tables.papers.add_row(city=m["city"], body=m["body"], kind=m["kind"], title=m["title"], title_en=m["title_en"],
                                      published=dt.date.fromisoformat(m["published"]), pages=m["pages"],
                                      source_url=m["source_url"], lang=m["lang"], text="", reader="claude",
                                      findings_count=0, created=C.now(), key=key, is_demo=False)
    here = {f["title"]: f for f in app_tables.findings.search(paper=p)}
    for f in list(here.values()):  # the clerk may have changed a title: the same finding sent again isn't a new one
        for c in app_tables.corrections.search(ref=f["ref"]):
            if c["hidden"]:  # a private name was taken out: sending the paper again must not bring it back
                return 200, C.ok(findings=0, notices=0)
            if c["field"] == "title":
                here.setdefault(c["old"], f)
    count = len({f["ref"] for f in here.values()})
    added = notices = 0
    for d in found:
        old = here.get(C.text(d["title"], 160))
        if old is None:
            old = here[C.text(d["title"], 160)] = Reader.add_finding(p, _finding(m["city"], d))
            added += 1
        elif len(app_tables.notices.search(finding=old)):
            continue
        notices += Docket.match_finding(old)  # also for a finding whose upload was cut off before its notices
    passages = [x for x in (p["text"] or "").split("\n\n") if x]
    passages += [x for x in C.text(meta.get("text"), 100000, multiline=True).split("\n\n") if x and x not in passages]
    p.update(findings_count=count + added, text="\n\n".join(passages)[:200000])
    saved = C.get_setting("intake_key") or {}
    C.set_setting("intake_key", dict(saved, last=C.iso(C.now()), papers=int(saved.get("papers") or 0) + int(first)))
    return 200, C.ok(findings=added, notices=notices)


@anvil.server.http_endpoint("/intake/ping", methods=["GET"])
def intake_ping(**kw):
    if not _key_ok():
        return _reply(401, C.fail("That key isn't valid. Make a new one at the Clerk's desk."))
    return _reply(200, C.ok(papers=len(app_tables.papers.search(is_demo=False))))


@anvil.server.http_endpoint("/intake/paper", methods=["POST"])
def intake_paper(**kw):
    if not _key_ok():
        return _reply(401, C.fail("That key isn't valid. Make a new one at the Clerk's desk."))
    status, data = receive(_body())
    return _reply(status, data)


@anvil.server.callable(require_user=True)
def intake_status():
    C.require_admin()
    saved = C.get_setting("intake_key") or {}
    return {"connected": bool(saved.get("hash")), "created": saved.get("created"), "last": saved.get("last"),
            "papers": int(saved.get("papers") or 0)}


@anvil.server.callable(require_user=True)
def intake_key_create():
    """A new key for the morning run (the old one stops working). Shown once, only its hash is kept."""
    C.require_admin()
    key = "ht_" + secrets.token_urlsafe(32)
    saved = C.get_setting("intake_key") or {}
    C.set_setting("intake_key", {"hash": _hash(key), "created": C.iso(C.now()), "last": saved.get("last"),
                                 "papers": int(saved.get("papers") or 0)})
    return C.ok(key=key)


@anvil.server.callable(require_user=True)
def intake_key_remove():
    C.require_admin()
    saved = C.get_setting("intake_key") or {}
    C.set_setting("intake_key", dict(saved, hash=""))
    return C.ok()
