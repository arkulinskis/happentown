"""Clients: many addresses for people who look after them for others (property managers, planning lawyers, agents).

A client is a name and a list of addresses; the report is made from the record when it is opened. Nothing here lands on the docket,
and nobody but the account's owner sees it. Free: one client with three addresses, with its report, print and spreadsheet file, so your own list can
always leave with you. The one-time unlock raises both numbers.
"""
import datetime as dt

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import DemoData
from . import Gazette as G
from . import Lifetime
from . import Sources as S
from . import Street
from . import Weekly

FREE = {"clients": 1, "places": 3}
FULL = {"clients": 60, "places": 100}  # places: per client
PERIODS = {"7": 7, "30": 30, "90": 90, "365": 365}


def limits(user):
    return FULL if Lifetime.unlocked(user) else FREE


def _own(client_id):
    me = C.require_user()
    c = C.row_by_id(app_tables.clients, client_id)
    return c if c is not None and c["user"] == me else None


def place_dict(p):
    return {"id": p.get_id(), "label": p["label"] or "", "address": p["address"] or "", "city": p["city"], "city_label": G.CITIES.get(p["city"], ""),
            "lat": p["lat"], "lng": p["lng"], "borough": p["borough"] or "", "exact": bool(p["exact"]), "placed": p["lat"] is not None}


def client_dict(c, with_places=False):
    places = [place_dict(p) for p in app_tables.client_places.search(tables.order_by("created", ascending=True), client=c)]
    out = {"id": c.get_id(), "name": c["name"] or "", "note": c["note"] or "", "radius": int(c["radius"] or 300),
           "radius_text": G.distance_text(c["radius"] or 300), "count": len(places), "unplaced": len([p for p in places if not p["placed"]])}
    if with_places:
        out["places"] = places
    return out


@anvil.server.callable(require_user=True)
def list_clients():
    me = C.require_user()
    rows = app_tables.clients.search(tables.order_by("created", ascending=True), user=me)
    return {"clients": [client_dict(c) for c in rows], "max": limits(me)["clients"], "max_places": limits(me)["places"], "unlocked": Lifetime.unlocked(me)}


@anvil.server.callable(require_user=True)
@tables.in_transaction
def save_client(name, note="", radius=300, client_id=None):
    me = C.require_user()
    name = C.text(name, 80)
    if len(name) < 2:
        return C.fail("Give the client a name.")
    try:
        radius = min(G.RADII, key=lambda r: abs(r - int(radius)))
    except (TypeError, ValueError):
        radius = 300
    data = {"name": name, "note": C.text(note, 500, multiline=True), "radius": radius}
    if client_id:
        c = _own(client_id)
        if c is None:
            return C.fail("That client isn't yours.")
        c.update(**data)
    else:
        top = limits(me)["clients"]
        if len(app_tables.clients.search(user=me)) >= top:
            return dict(C.fail("You have %d of %d clients." % (top, top)), locked=top < FULL["clients"])
        c = app_tables.clients.add_row(user=me, created=C.now(), **data)
    return C.ok(client=client_dict(c))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def delete_client(client_id):
    c = _own(client_id)
    if c is None:
        return C.fail("That client isn't yours.")
    for p in app_tables.client_places.search(client=c):
        p.delete()
    c.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def add_places(client_id, city, text):
    """One address per line. A street the record doesn't know is kept without a point, and says so, until the pin is set."""
    me = C.require_user()
    c = _own(client_id)
    if c is None:
        return C.fail("That client isn't yours.")
    if city not in G.CITIES:
        return C.fail("Pick Montréal or Riga.")
    lines = []
    for line in C.text(text, 12000, multiline=True).split("\n"):
        line = C.text(line, 160)
        if len(line) >= 3 and line not in lines:
            lines.append(line)
    if not lines:
        return C.fail("Type or paste at least one address.")
    have = {p["address"] for p in app_tables.client_places.search(client=c)}
    lines = [x for x in lines if x not in have]
    top = limits(me)["places"]
    room = top - len(have)
    if len(lines) > room:
        return dict(C.fail("There is room for %d more addresses for this client, and you pasted %d." % (max(0, room), len(lines))), locked=top < FULL["places"])
    unknown = 0
    for a in lines:
        p = G.find_place(city, a)
        unknown += p is None
        app_tables.client_places.add_row(client=c, label="", city=city, address=a, lat=p["lat"] if p else None, lng=p["lng"] if p else None,
                                         borough=p["borough"] if p else "", exact=False, created=C.now())
    return C.ok(added=len(lines), unknown=unknown, client=client_dict(c, True))


def _own_place(place_id):
    me = C.require_user()
    p = C.row_by_id(app_tables.client_places, place_id)
    return p if p is not None and p["client"] is not None and p["client"]["user"] == me else None


@anvil.server.callable(require_user=True)
@tables.in_transaction
def set_place_pin(place_id, lat, lng):
    p = _own_place(place_id)
    if p is None:
        return C.fail("That address isn't yours.")
    try:
        lat, lng = float(lat), float(lng)
    except (TypeError, ValueError):
        return C.fail("Put the pin on the building first.")
    if not G.in_city(p["city"], lat, lng):
        return C.fail("That point isn't in %s." % G.CITIES[p["city"]])
    p.update(lat=round(lat, 6), lng=round(lng, 6), exact=True, borough=Street.nearest_borough(p["city"], lat, lng) or p["borough"])
    return C.ok(place=place_dict(p))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def delete_place(place_id):
    p = _own_place(place_id)
    if p is None:
        return C.fail("That address isn't yours.")
    p.delete()
    return C.ok()


def report(c, days):
    from . import Record as R
    today = C.now().date()
    since = today - dt.timedelta(days=days - 1)
    places = list(app_tables.client_places.search(tables.order_by("created", ascending=True), client=c))
    by_city = {}
    for city in {p["city"] for p in places}:
        by_city[city] = [f for f in app_tables.findings.search(city=city) if f["lat"] is not None and S.entered_day(f) is not None
                         and S.entered_day(f) >= since]
    briefs, out = {}, []
    for p in places:
        items = []
        if p["lat"] is not None:
            for f in by_city[p["city"]]:
                if abs(f["lat"] - p["lat"]) > 0.03:  # 3 km north or south: outside every circle
                    continue
                d = G.distance_m(p["lat"], p["lng"], f["lat"], f["lng"])
                if d is not None and d <= float(c["radius"] or 300):
                    k = f.get_id()
                    if k not in briefs:
                        briefs[k] = R.finding_brief(f)
                    items.append(dict(briefs[k], distance_text=G.distance_text(d), _d=d))
        items.sort(key=lambda b: ((b["deadline_days"] if b["deadline_days"] is not None else -1) < 0, b["deadline"] or "", b["_d"]))
        for b in items:
            b.pop("_d")
        out.append(dict(place_dict(p), items=items))
    return out, len(briefs)


@anvil.server.callable(require_user=True)
def get_client(client_id, period="30"):
    DemoData.ensure_loaded()
    me = C.require_user()
    c = _own(client_id)
    if c is None:
        return C.fail("That client isn't yours.")
    places, n = report(c, PERIODS.get(str(period), 30))
    updated = [{"city_label": G.CITIES[k], "entered": C.iso(S.record_updated(k)[0])} for k in G.CITIES if any(p["city"] == k for p in places)]
    return C.ok(client=client_dict(c), places=places, findings=n, period=str(period) if str(period) in PERIODS else "30", updated=updated,
                max_places=limits(me)["places"], today=C.iso(C.now().date()))


@anvil.server.callable(require_user=True)
def client_csv(client_id, period="30"):
    c = _own(client_id)
    if c is None:
        return C.fail("That client isn't yours.")
    places, _n = report(c, PERIODS.get(str(period), 30))
    rows = [Weekly.csv_line(Weekly.CSV_HEAD)]
    for p in places:
        for b in p["items"]:
            rows.append(Weekly.csv_row(c["name"], p["address"], b))
        if not p["items"]:
            why = "Nothing in the record for this circle and period" if p["placed"] else "Not placed on the map yet, so nothing was checked"
            rows.append(Weekly.csv_line([c["name"], p["address"], "", "", why] + [""] * (len(Weekly.CSV_HEAD) - 5)))
    return C.ok(csv="\ufeff" + "\r\n".join(rows) + "\r\n", count=len(rows) - 1, filename="happentown-client-%s.csv" % (Weekly.slug(c["name"]) or "report"))
