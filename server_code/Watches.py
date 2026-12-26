"""Watches ("notices of interest"): a place, a radius, a role and the topics someone follows.

Saving a watch re-judges every finding in its city (Docket.match_watch), so the docket fills at once.
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G
from . import Docket
from . import DemoData
from . import Lifetime

MAX_WATCHES = 12
MAX_UNLOCKED = 60  # with the one-time unlock


def max_watches(user):
    return MAX_UNLOCKED if Lifetime.unlocked(user) else MAX_WATCHES


def watch_dict(w):
    role = G.ROLE.get(w["role"])
    counts = {"affects": 0, "look": 0, "record": 0}
    for n in app_tables.notices.search(watch=w):
        counts[n["level"]] = counts.get(n["level"], 0) + 1
    topics = list(w["topics"] or [])
    return {"id": w.get_id(), "name": w["name"] or "", "city": w["city"], "city_label": G.CITIES.get(w["city"], ""),
            "address": w["address"] or "", "lat": w["lat"], "lng": w["lng"], "borough": w["borough"] or "",
            "radius": int(w["radius"] or 300), "radius_text": G.distance_text(w["radius"] or 300),
            "role": w["role"] or "resident", "role_label": role[1] if role else "",
            "partner": role[3] if role else "", "partner_url": role[4] if role else "",
            "topics": topics, "topic_labels": ", ".join(G.TOPIC_LABEL.get(t, t) for t in topics),
            "active": w["active"] is not False, "counts": counts, "demo": bool(w["is_demo"])}


@anvil.server.callable(require_user=True)
def list_watches():
    DemoData.ensure_loaded()
    me = C.require_user()
    rows = app_tables.watches.search(tables.order_by("created", ascending=True), user=me)
    return {"watches": [watch_dict(w) for w in rows], "samples": samples(), "max": max_watches(me), "free_max": MAX_WATCHES}


def samples():
    try:
        from . import demo_content
        return [{"key": s["key"], "label": s["label"], "name": s["name"], "city": s["city"],
                 "city_label": G.CITIES.get(s["city"], ""), "role": s["role"]}
                for s in demo_content.SAMPLE_WATCHES]
    except Exception:
        return []


@anvil.server.callable(require_user=True)
def locate(city, text):
    """Where a typed address is, from the street gazetteer (the watch dialog's Find button)."""
    C.require_user()
    if city not in G.CITIES:
        return C.fail("Pick Montréal or Riga.")
    text = C.text(text, 160)
    if len(text) < 3:
        return C.fail("Type a street address, like 4520 Rue Saint-Denis.")
    p = G.find_place(city, text)
    if p is None:
        return C.fail("I couldn't find that street in %s yet. Try the street's full name." % G.CITIES[city])
    return C.ok(place=p)


def _clean(data):
    data = data if isinstance(data, dict) else {}
    city = data.get("city")
    if city not in G.CITIES:
        return None, "Pick Montréal or Riga."
    name = C.text(data.get("name"), 60)
    address = C.text(data.get("address"), 160)
    if len(address) < 3:
        return None, "Type the address you want to watch."
    try:
        lat, lng = float(data.get("lat") or "x"), float(data.get("lng") or "x")
    except (TypeError, ValueError):
        p = G.find_place(city, address)
        if p is None:
            return None, "I couldn't place that address. Press Find and pick the street."
        lat, lng = p["lat"], p["lng"]
        data["borough"] = p["borough"]
    if not G.in_city(city, lat, lng):
        return None, "That point isn't in %s." % G.CITIES[city]
    try:
        radius = int(data.get("radius") or 300)
    except (TypeError, ValueError):
        radius = 300
    radius = min(G.RADII, key=lambda r: abs(r - radius))
    role = data.get("role") if data.get("role") in G.ROLE else "resident"
    topics = [t for t in (data.get("topics") or []) if t in G.TOPIC_LABEL]
    if not topics:
        return None, "Follow at least one topic."
    return {"city": city, "name": name or address, "address": address, "lat": lat, "lng": lng,
            "borough": C.text(data.get("borough"), 80), "radius": radius, "role": role, "topics": topics}, None


@anvil.server.callable(require_user=True)
def save_watch(data, watch_id=None):
    """Create or update a watch, then judge the record against it. Returns the watch and how many findings reach it."""
    me = C.require_user()
    clean, err = _clean(data)
    if err:
        return C.fail(err)
    if watch_id:
        w = C.row_by_id(app_tables.watches, watch_id)
        if w is None or w["user"] != me:
            return C.fail("That watch isn't yours.")
        w.update(**clean)
    else:
        top = max_watches(me)
        if len(app_tables.watches.search(user=me)) >= top:
            return dict(C.fail("You can keep up to %d watches. Remove one first." % top), locked=top == MAX_WATCHES)
        if C.rate_limited("save_watch", 40, 3600):
            return C.fail("That's a lot of watches in one hour. Please try again later.")
        w = app_tables.watches.add_row(user=me, created=C.now(), active=True, is_demo=False, **clean)
    n = Docket.match_watch(w)
    return C.ok(watch=watch_dict(w), found=n)


@anvil.server.callable(require_user=True)
def add_sample_watch(key):
    """One click: a ready-made watch from the demo (a restaurant on Saint-Denis, a hotel in Vecrīga...)."""
    me = C.require_user()
    from . import demo_content
    s = next((x for x in demo_content.SAMPLE_WATCHES if x["key"] == key), None)
    if s is None:
        return C.fail("That example isn't available.")
    for w in app_tables.watches.search(user=me, name=s["name"]):
        return C.ok(watch=watch_dict(w), found=len(app_tables.notices.search(watch=w)), existed=True)
    top = max_watches(me)
    if len(app_tables.watches.search(user=me)) >= top:
        return dict(C.fail("You can keep up to %d watches. Remove one first." % top), locked=top == MAX_WATCHES)
    p = G.find_place(s["city"], s["address"])
    w = app_tables.watches.add_row(user=me, created=C.now(), active=True, is_demo=False, city=s["city"],
                                   name=s["name"], address=s["address"], lat=s["lat"], lng=s["lng"],
                                   borough=(p or {}).get("borough", ""), radius=s["radius"], role=s["role"],
                                   topics=list(s["topics"]))
    return C.ok(watch=watch_dict(w), found=Docket.match_watch(w))


@anvil.server.callable(require_user=True)
def set_watch_active(watch_id, flag):
    me = C.require_user()
    w = C.row_by_id(app_tables.watches, watch_id)
    if w is None or w["user"] != me:
        return C.fail("That watch isn't yours.")
    w["active"] = bool(flag)
    Docket.match_watch(w)
    return C.ok(watch=watch_dict(w))


@anvil.server.callable(require_user=True)
def delete_watch(watch_id):
    me = C.require_user()
    w = C.row_by_id(app_tables.watches, watch_id)
    if w is None:
        return C.ok()
    if w["user"] != me:
        return C.fail("That watch isn't yours.")
    for n in app_tables.notices.search(watch=w):
        n.delete()
    w.delete()
    return C.ok()
