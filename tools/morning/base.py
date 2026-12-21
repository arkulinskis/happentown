"""Shared by every step: folders, settings, polite downloads, the local memory of papers (SQLite), text folding."""
import datetime as dt
import json
import os
import pathlib
import re
import sqlite3
import threading
import time
import unicodedata
from urllib.parse import urlparse

import requests

SITE = os.environ.get("HT_SITE", "https://happentown.arkvital.com").rstrip("/")
HOME = pathlib.Path(os.environ.get("HT_HOME") or pathlib.Path(os.environ["LOCALAPPDATA"]) / "HappenTown")
HOME.mkdir(parents=True, exist_ok=True)
USER_AGENT = "Mozilla/5.0 (compatible; CouncilReader/1.0)"
MB = 1024 * 1024


class StepError(Exception):
    """A problem worth showing to the user in one sentence."""


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


# ------------------------------------------------------------------ settings (the site key)
def settings():
    try:
        return json.loads((HOME / "settings.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_settings(**kw):
    (HOME / "settings.json").write_text(json.dumps(dict(settings(), **kw)), encoding="utf-8")


# ------------------------------------------------------------------ downloads: one at a time per site, with a pause
_locks, _last, _guard = {}, {}, threading.Lock()
PAUSE = {"www.vestnesis.lv": 1.2}  # their robots.txt asks for 1 second


def _request(method, url, **kw):
    host = urlparse(url).netloc
    with _guard:
        lock = _locks.setdefault(host, threading.Lock())
    with lock:
        wait = _last.get(host, 0) + PAUSE.get(host, 0.4) - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            return requests.request(method, url, headers={"User-Agent": USER_AGENT}, timeout=(15, 90), **kw)
        finally:
            _last[host] = time.time()


def fetch(url, max_mb=60, params=None):
    """The page's bytes. Two tries; raises StepError in plain words."""
    problem = ""
    for attempt in range(2):
        try:
            with _request("GET", url, stream=True, params=params) as r:
                if r.status_code != 200:
                    problem = "answered %d" % r.status_code
                else:
                    out = bytearray()
                    for chunk in r.iter_content(MB):
                        out += chunk
                        if len(out) > max_mb * MB:
                            raise StepError("%s is larger than %d MB" % (url, max_mb))
                    return bytes(out)
        except requests.RequestException as e:
            problem = "didn't answer (%s)" % type(e).__name__
        if attempt == 0:
            time.sleep(3)
    raise StepError("%s %s" % (urlparse(url).netloc, problem))


def pdf_exists(url):
    """Montréal's document server answers 200 with a web page for a missing file, so the type decides."""
    try:
        r = _request("HEAD", url, allow_redirects=True)
    except requests.RequestException as e:
        raise StepError("%s didn't answer (%s)" % (urlparse(url).netloc, type(e).__name__))
    return r.status_code == 200 and "pdf" in (r.headers.get("Content-Type") or "").lower()


# ------------------------------------------------------------------ the local memory
class Store:
    """papers.state: new -> ready (text read, findings checked) -> sent | held | empty | skipped. `tries` counts failures."""

    def __init__(self, path=None):
        self.db = sqlite3.connect(str(path or HOME / "papers.db"), check_same_thread=False)
        self.lock = threading.RLock()
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS papers(key TEXT PRIMARY KEY, source TEXT, state TEXT, title TEXT, published TEXT,
                meta TEXT, findings TEXT, reason TEXT, tries INTEGER DEFAULT 0, changed TEXT);
            CREATE TABLE IF NOT EXISTS sittings(key TEXT PRIMARY KEY, day TEXT, data TEXT);""")

    def get(self, key):
        with self.lock:
            r = self.db.execute("SELECT * FROM papers WHERE key=?", (key,)).fetchone()
        return self._row(r) if r else None

    @staticmethod
    def _row(r):
        d = dict(r)
        d["meta"] = json.loads(d["meta"])
        d["findings"] = json.loads(d["findings"] or "[]")
        return d

    def add(self, meta, state="new", reason=""):
        with self.lock, self.db:
            self.db.execute("INSERT OR IGNORE INTO papers(key,source,state,title,published,meta,reason,changed) VALUES(?,?,?,?,?,?,?,?)",
                            (meta["key"], meta["source"], state, meta["title"], meta["published"],
                             json.dumps(meta, ensure_ascii=False), reason, now()))

    def update(self, key, **kw):
        for k in ("meta", "findings"):
            if k in kw:
                kw[k] = json.dumps(kw[k], ensure_ascii=False)
        kw["changed"] = now()
        with self.lock, self.db:
            self.db.execute("UPDATE papers SET %s WHERE key=?" % ",".join(k + "=?" for k in kw), (*kw.values(), key))

    def failed(self, key, reason):
        with self.lock, self.db:
            self.db.execute("UPDATE papers SET tries=tries+1, reason=?, changed=? WHERE key=?", (reason[:400], now(), key))

    def waiting(self, state, limit=1000, max_tries=4):
        with self.lock:
            rows = self.db.execute("SELECT * FROM papers WHERE state=? AND tries<? ORDER BY published DESC, key DESC LIMIT ?",
                                   (state, max_tries, limit)).fetchall()
        return [self._row(r) for r in rows]

    def counts(self):
        with self.lock:
            return dict(self.db.execute("SELECT state, COUNT(*) FROM papers GROUP BY state").fetchall())

    def stuck(self, max_tries=4):
        with self.lock:
            return self.db.execute("SELECT COUNT(*) FROM papers WHERE tries>=? AND state IN ('new','ready')", (max_tries,)).fetchone()[0]

    def remember_sitting(self, key, day, data):
        with self.lock, self.db:
            self.db.execute("INSERT OR REPLACE INTO sittings VALUES(?,?,?)", (key, day, json.dumps(data, ensure_ascii=False)))

    def sittings(self, since):
        with self.lock:
            return [json.loads(r[0]) for r in self.db.execute("SELECT data FROM sittings WHERE day>=? ORDER BY day", (since,))]


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def squeeze(s):
    return re.sub(r"\s+", " ", s or "").strip()
