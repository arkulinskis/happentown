"""Public pages for one address: "Filed on your street" (one printable page) and the little street model on the first screen.

street_letter reads only real findings. The fictional demo papers can never be on it, also when nothing real was found.
It prints no names of people: findings with a private person are dropped before they enter the record (tools/morning/checks.py, the
clerk), and this page adds nothing to them. An address typed here isn't stored.
"""
import datetime as dt

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import DemoData
from . import Gazette as G
from . import Sources as S

NOT_COVERED = {
    "mtl": ["Extraordinary sittings and the executive committee", "Permits that need no council decision or public notice",
            "Papers published as scanned images", "Police, court and tax files"],
    "rix": ["Papers published only on riga.lv", "Building cases that are not new buildings, demolitions, conversions or restorations",
            "Papers published as scanned images", "Police, court and tax files"],
}
MONTHS_BACK = 365


def site():
    from . import seo_routes
    return seo_routes.origin()


def point(city, address, lat, lng):
    """A point someone set on the map, or the street's known point. (place dict, exact?)"""
    try:
        lat, lng = float(lat), float(lng)
        if G.in_city(city, lat, lng):
            p = G.find_place(city, address)
            near = nearest_borough(city, lat, lng)
            return {"lat": round(lat, 6), "lng": round(lng, 6), "borough": near or (p["borough"] if p else ""), "name": p["name"] if p else ""}, True
    except (TypeError, ValueError):
        pass
    return G.find_place(city, address), False


def nearest_borough(city, lat, lng):
    from . import Intake
    return Intake._nearest_borough(city, lat, lng)


@anvil.server.callable
def find_address(city, text):
    """Where a typed address is (public: the street letter's Find button)."""
    DemoData.ensure_loaded()
    if city not in G.CITIES:
        return C.fail("Pick Montréal or Riga.")
    text = C.text(text, 160)
    if len(text) < 3:
        return C.fail("Type a street address, like 4520 Rue Saint-Denis.")
    p = G.find_place(city, text)
    lat, lng = G.CITY_CENTRE[city]
    return C.ok(place=p, known=p is not None, center=[p["lat"], p["lng"]] if p else [lat, lng])


@anvil.server.callable
def street_letter(city, address, lat=None, lng=None, radius=500):
    DemoData.ensure_loaded()
    if city not in G.CITIES:
        return C.fail("Pick Montréal or Riga.")
    address = C.text(address, 120)
    if len(address) < 3:
        return C.fail("Type a street address first.")
    p, exact = point(city, address, lat, lng)
    if p is None:
        return C.fail("I don't know that street yet. Put the pin on the building, then make the page.")
    try:
        radius = min(G.RADII, key=lambda r: abs(r - int(radius)))
    except (TypeError, ValueError):
        radius = 500
    since = C.now().date() - dt.timedelta(days=MONTHS_BACK)
    hits = []
    for f in app_tables.findings.search(tables.order_by("published", ascending=False), city=city, is_demo=False):
        if f["published"] is None or f["published"] < since:
            continue
        d = G.distance_m(p["lat"], p["lng"], f["lat"], f["lng"])
        if d is not None and d <= radius:
            hits.append((f, d))
    from . import Record as R
    today = C.now().date()  # open comment days first, soonest first; then the newest papers
    hits.sort(key=lambda x: (0, x[0]["deadline"].toordinal()) if x[0]["deadline"] and x[0]["deadline"] >= today else (1, -x[0]["published"].toordinal()))
    items = []
    for f, d in hits[:5]:  # five fit on one printed page
        b = R.finding_brief(f)
        b["distance_text"] = G.distance_text(d)
        b["deadline_open"] = b["deadline_days"] is not None and b["deadline_days"] >= 0
        items.append(b)
    entered, newest = S.record_updated(city)
    return C.ok(address=address, city=city, city_label=G.CITIES[city], lat=p["lat"], lng=p["lng"], borough=p["borough"], exact=exact,
                radius=radius, radius_text=G.distance_text(radius), items=items, total=len(hits), printed=C.iso(C.now().date()),
                since=C.iso(since), entered=C.iso(entered), newest=C.iso(newest), not_covered=NOT_COVERED[city],
                site=site(), papers=len(app_tables.papers.search(city=city, is_demo=False)))


BLOCK_REFS = ["HT-MTL-0401", "HT-MTL-0417", "HT-MTL-0422", "HT-MTL-0424", "HT-MTL-0430", "HT-MTL-0421", "HT-MTL-0470", "HT-MTL-0471", "HT-MTL-0472"]


def _flag(f):
    starts, ends, _line = S.work_dates(f)
    return {"id": f["ref"], "title": f["title"], "topic": f["topic"], "topic_label": G.TOPIC_LABEL.get(f["topic"], ""),
            "status_label": G.STATUS_LABEL.get(f["status"], ""), "status": f["status"], "filed": C.iso(f["published"]),
            "starts": C.iso(starts), "ends": C.iso(ends), "address": f["address"] or f["borough"] or "", "demo": bool(f["is_demo"]),
            "numbers": S.file_numbers(f)}


@anvil.server.callable
def get_block():
    """Flags for the street model on the first screen: the fictional Saint-Denis papers, or real ones once the demo is removed."""
    DemoData.ensure_loaded()
    rows = [f for f in (app_tables.findings.get(ref=r) for r in BLOCK_REFS) if f is not None]
    if not rows:
        rows = [f for f in app_tables.findings.search(tables.order_by("published", ascending=False), city="mtl", is_demo=False)
                if f["lat"] is not None][:9]
    return {"flags": [_flag(f) for f in rows], "demo": any(f["is_demo"] for f in rows), "today": C.iso(C.now().date())}


@anvil.server.callable(require_user=True)
def street_letters(city, lines, radius=500):
    """Street pages for up to 30 addresses at once (the one-time unlock). One address is free for anyone."""
    from . import Lifetime
    if not Lifetime.unlocked(C.require_user()):
        return dict(C.fail("Pages for many addresses at once are part of the one-time unlock. One address at a time is free."), locked=True)
    out = []
    for line in C.text(lines, 6000, multiline=True).split("\n"):
        line = C.text(line, 120)
        if len(line) >= 3 and line not in out:
            out.append(line)
    if not out:
        return C.fail("Type or paste at least one address.")
    if len(out) > 30:
        return C.fail("30 addresses at a time, please. You pasted %d." % len(out))
    pages, unknown = [], []
    for a in out:
        r = street_letter(city, a, None, None, radius)
        (pages if r.get("ok") else unknown).append(r if r.get("ok") else a)
    return C.ok(pages=pages, unknown=unknown)
