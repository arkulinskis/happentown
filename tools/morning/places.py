"""Puts an address on the map with the two cities' own address files (open data, CC BY), kept on this PC, refreshed monthly.
A number that exists gives the building. A street without a number only gives a point when the street is short: a pin in the
middle of a 15 km street would tell the wrong people "this affects you"."""
import csv
import io
import json
import re
import sqlite3
import time
import xml.etree.ElementTree as ET

from .base import HOME, fetch, fold

FILES = {
    "mtl": "https://donnees.montreal.ca/dataset/63317d72-426e-41fa-bfef-b0f28bb06ce1/resource/fed5fd02-5535-458e-b13f-66e7a31a6d78/download/adresses.csv",
    "rix": "https://data.gov.lv/dati/dataset/4e2bd2d1-69e1-4598-b2f0-713e963e55e3/resource/5b309cf7-2da4-412f-9710-c9cbed1e8383/download/adreses.kml",
}
DB = HOME / "places.db"
LINKS = {"de", "du", "des", "la", "le", "les", "l", "d", "x"}
GENERIC = {"rue", "avenue", "av", "boulevard", "boul", "bd", "chemin", "ch", "place", "cote", "rang", "ruelle", "square", "montee",
           "terrasse", "croissant", "impasse", "allee", "promenade", "autoroute", "route", "cours", "passage"}
COMPASS = {"est": "e", "ouest": "o", "nord": "n", "sud": "s", "e": "e", "o": "o", "n": "n", "s": "s"}
SHORT_STREET_M = 700


def street_key(city, s):
    """(generic word, the name's words, compass) for Montréal; ('', the name, '') for Riga."""
    words = re.findall(r"[a-z0-9]+", fold(s))
    if city == "rix":
        swap = {"iela": "iela", "ielas": "iela", "gatves": "gatve", "bulvari": "bulvaris", "bulvara": "bulvaris", "laukuma": "laukums",
                "prospekta": "prospekts", "dambi": "dambis", "dambja": "dambis", "krastmalas": "krastmala"}
        return "", " ".join(swap.get(w, w) for w in words), ""
    side = COMPASS[words.pop()] if len(words) > 1 and words[-1] in COMPASS else ""
    generic = ""
    if len(words) > 1:
        at = 0 if words[0] in GENERIC else -1 if words[-1] in GENERIC else None  # "rue Rachel", "1re Avenue"
        if at is not None:
            generic = words.pop(at)
    generic = {"av": "avenue", "boul": "boulevard", "bd": "boulevard", "ch": "chemin"}.get(generic, generic)
    core = [w for w in words if w not in LINKS]
    return generic, " ".join({"st": "saint", "ste": "sainte"}.get(w, w) for w in core), side


def _rows_mtl(data):
    for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        a, b = (re.match(r"\d+", r[k] or "") for k in ("ADDR_DE", "ADDR_A"))
        if a and r["LATITUDE"]:
            g, core, _ = street_key("mtl", "%s %s" % (r["GENERIQUE"], r["SPECIFIQUE"]))
            side = COMPASS.get(fold(r["ORIENTATION"]), "")
            yield "mtl", g, core, side, int(a.group()), int((b or a).group()), "", float(r["LATITUDE"]), float(r["LONGITUDE"])


def _rows_rix(data):
    ns = "{http://www.opengis.net/kml/2.2}"
    for pm in ET.fromstring(data).iter(ns + "Placemark"):
        v = {d.get("name"): d.text or "" for d in pm.iter(ns + "SimpleData")}
        point = pm.find(".//%scoordinates" % ns)
        m = re.match(r"(\d+)\s*(.*)", v.get("numurs", ""))
        if m and point is not None and v.get("iela"):
            lng, lat = point.text.split(",")[:2]
            yield "rix", "", street_key("rix", v["iela"])[1], "", int(m.group(1)), int(m.group(1)), \
                re.sub(r"\W", "", fold(m.group(2))), float(lat), float(lng)


class Places:
    def __init__(self, path=DB):
        self.path = path

    def ready(self, log=lambda s: None):
        """Builds the index when it's missing or a month old. An old one keeps working if a download fails."""
        if self.path.exists() and time.time() - self.path.stat().st_mtime < 30 * 86400:
            return
        log("Fetching the two cities' address books (once a month)")
        try:
            rows = list(_rows_mtl(fetch(FILES["mtl"], max_mb=150)))
            rix = list(_rows_rix(fetch(FILES["rix"], max_mb=100)))
            if len(rows) < 100000 or len(rix) < 10000:
                raise ValueError("the address files look incomplete (%d, %d)" % (len(rows), len(rix)))
            tmp = self.path.with_suffix(".new")
            tmp.unlink(missing_ok=True)
            db = sqlite3.connect(str(tmp))
            db.execute("CREATE TABLE a(city,generic,core,side,n1 INT,n2 INT,suffix,lat REAL,lng REAL)")
            db.executemany("INSERT INTO a VALUES(?,?,?,?,?,?,?,?,?)", rows + rix)
            db.execute("CREATE INDEX i ON a(city,core,n1)")
            db.commit()
            db.close()
            tmp.replace(self.path)
        except Exception:
            if not self.path.exists():
                raise
            log("The address books couldn't be refreshed; using last month's")

    def find(self, city, address):
        """(lat, lng, "building" | "street") or None."""
        s = re.sub(r"^(\d{1,2})[ \u00a0\u202f](\d{3})\b", r"\1\2", squeeze_address(address))  # "11 411, avenue X"
        if city == "rix":
            m = re.search(r"^(.*?\b(?:iel[aā]s?|gatv\w+|bulv\w+|laukum\w+|prospekt\w+|damb\w+|krastmal\w+))\s*(\d+)?\s*([a-zA-Z](?!\w))?\s*(k-?\s?\d+)?", s, re.I)
            if not m:
                return None
            street, num, suffix = m.group(1), m.group(2), re.sub(r"\W", "", fold((m.group(3) or "") + (m.group(4) or "")))
        else:
            m = re.match(r"^(\d+)?(?:\s?[A-Za-z](?=[ ,]))?(?:\s?(?:-|–|à|et)\s?\d+)?\s*,?\s*(.*)$", s)
            num, street, suffix = m.group(1), re.split(r"[,(]", m.group(2))[0], ""
        generic, core, side = street_key(city, street)
        if not core:
            return None
        db = sqlite3.connect(str(self.path))
        try:
            rows = db.execute("SELECT generic,side,n1,n2,suffix,lat,lng FROM a WHERE city=? AND core=?", (city, core)).fetchall()
        finally:
            db.close()
        for i, want in ((0, generic), (1, side)):  # prefer the right kind of street and the right side of town
            same = [r for r in rows if want and r[i] == want]
            if same:
                rows = same
            elif i == 1 and want and any(r[1] for r in rows):
                return None  # "Est" asked, only "Ouest" exists
        if num:
            n = int(num)
            hits = [r for r in rows if r[2] <= n <= r[3] and (r[3] - r[2] < 2 or (n - r[2]) % 2 == 0)]
            hits = [r for r in hits if r[4] == suffix] or hits
            return (hits[0][5], hits[0][6], "building") if hits and _spread(hits) < 400 else None
        if rows and _spread(rows) < SHORT_STREET_M:
            return sum(r[5] for r in rows) / len(rows), sum(r[6] for r in rows) / len(rows), "street"
        return None


def squeeze_address(s):
    return re.sub(r"\s+", " ", s or "").strip(" .;,")


def _spread(rows):
    """Metres across the box around these points."""
    lats, lngs = [r[5] for r in rows], [r[6] for r in rows]
    return max((max(lats) - min(lats)) * 111000, (max(lngs) - min(lngs)) * 75000)
