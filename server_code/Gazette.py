"""The rules of the court: cities, topics, roles, distances, and how a finding is judged against a watch.

Every other HappenTown module uses these. get_meta() hands the lists to the browser in one call.

Levels (the "verdict stamp" on a notice):
    affects  within the watch's radius AND a topic the watch follows
    look     within the radius on another topic, or a followed topic just outside (up to 2x the radius)
    record   a followed topic further out in the same borough (or 3x the radius), or a city-wide rule on a followed topic
"""
import math
import re
import unicodedata

import anvil.server
from anvil.tables import app_tables

CITIES = {"mtl": "Montréal", "rix": "Riga"}
CITY_CENTRE = {"mtl": (45.5088, -73.5878), "rix": (56.9496, 24.1052)}
CITY_BOX = {"mtl": (45.40, 45.71, -73.98, -73.47), "rix": (56.85, 57.09, 23.93, 24.33)}

TOPICS = [
    ("permits", "Building permits"), ("zoning", "Zoning"), ("terraces", "Terraces"), ("roadworks", "Roadworks"),
    ("liquor", "Liquor & late hours"), ("short_term", "Short-term rentals"), ("heritage", "Heritage"),
    ("trees", "Trees & parks"), ("noise", "Events & noise"), ("budget", "Taxes & budget"),
    ("housing", "Rental housing"), ("transit", "Parking & transit"),
]
TOPIC_LABEL = dict(TOPICS)
CITY_WIDE = {"budget", "short_term", "housing"}  # rules that reach everyone in the city who follows them

ROLES = [
    ("restaurant", "I run a restaurant or café", ["terraces", "liquor", "roadworks", "noise", "permits", "transit"],
     "PlanPlate", "https://planplate-test.anvil.app"),
    ("landlord", "I rent out apartments", ["housing", "short_term", "permits", "zoning", "budget", "heritage"],
     "Good Landlord", "https://good-landlord.anvil.app"),
    ("hotel", "I run a hotel or guesthouse", ["short_term", "heritage", "roadworks", "noise", "liquor", "transit", "terraces"],
     "ArviStay", "https://arvistay.com"),
    ("resident", "I live here", ["zoning", "permits", "trees", "roadworks", "noise", "transit"], "", ""),
]
ROLE = {r[0]: r for r in ROLES}
RADII = [150, 300, 500, 1000, 2000]

LEVELS = [("affects", "Affects you"), ("look", "Worth a look"), ("record", "For the record")]
LEVEL_LABEL = dict(LEVELS)
LEVEL_RANK = {"affects": 0, "look": 1, "record": 2}

KINDS = [("minutes", "Minutes"), ("agenda", "Agenda"), ("register", "Permit register"), ("bylaw", "Bylaw"),
         ("notice", "Public notice")]
KIND_LABEL = dict(KINDS)
STATUS_LABEL = {"requested": "Requested", "proposed": "Proposed", "adopted": "Adopted", "granted": "Granted",
                "refused": "Refused", "scheduled": "Scheduled", "under_review": "Under review"}


def distance_m(lat1, lng1, lat2, lng2):
    """Metres between two points (haversine)."""
    if None in (lat1, lng1, lat2, lng2):
        return None
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def distance_text(m):
    if m is None:
        return ""
    if m < 1000:
        return "%d m" % (int(round(m / 10.0)) * 10)
    return "%.1f km" % (m / 1000.0)


def in_city(city, lat, lng):
    box = CITY_BOX.get(city)
    if not box or lat is None or lng is None:
        return False
    return box[0] <= lat <= box[1] and box[2] <= lng <= box[3]


def base_borough(name):
    """'Le Plateau-Mont-Royal (Mile End)' -> 'Le Plateau-Mont-Royal'."""
    return (name or "").split(" (")[0].strip()


def judge(watch, finding):
    """(level, reasons, distance) for one finding against one watch, or (None, [], d) when it doesn't reach it.
    watch / finding: dicts or rows with lat, lng, city, borough, topic(s), radius."""
    if watch["city"] != finding["city"]:
        return None, [], None
    topics = list(watch["topics"] or [])
    topic = finding["topic"]
    follows = topic in topics
    radius = float(watch["radius"] or 300)
    d = distance_m(watch["lat"], watch["lng"], finding["lat"], finding["lng"])
    same_borough = bool(watch["borough"]) and base_borough(watch["borough"]) == base_borough(finding["borough"])
    tl = TOPIC_LABEL.get(topic, topic)
    name = watch["name"] or "your watch"
    reasons = []
    level = None
    if d is not None and d <= radius:
        reasons.append("%s from %s, inside your %s circle" % (distance_text(d), name, distance_text(radius)))
        if follows:
            level = "affects"
            reasons.append("%s is a topic you follow" % tl)
        else:
            level = "look"
            reasons.append("Close by, though %s isn't on your list" % tl.lower())
    elif follows and d is not None and d <= 2 * radius:
        level = "look"
        reasons.append("%s from %s, just outside your %s circle" % (distance_text(d), name, distance_text(radius)))
        reasons.append("%s is a topic you follow" % tl)
    elif follows and ((d is not None and d <= 3 * radius) or same_borough):
        level = "record"
        reasons.append("Same borough as %s (%s away)" % (name, distance_text(d)) if same_borough
                       else "%s from %s" % (distance_text(d), name))
        reasons.append("%s is a topic you follow" % tl)
    elif follows and topic in CITY_WIDE:
        level = "record"
        reasons.append("A city-wide rule on %s, a topic you follow" % tl.lower())
    if level and watch["role"] in ROLE:
        role = watch["role"]
        hint = ROLE_HINTS.get((role, topic))
        if hint:
            reasons.append(hint)
    return level, reasons, d


ROLE_HINTS = {
    ("restaurant", "terraces"): "Terraces next door change foot traffic and the sidewalk in front of you",
    ("restaurant", "liquor"): "Licences nearby shape late-evening competition and noise rules",
    ("restaurant", "roadworks"): "Works on your block can close parking and deliveries",
    ("landlord", "housing"): "Rental rules change what you owe your tenants",
    ("landlord", "short_term"): "Short-term rental rules decide what your units may be used for",
    ("landlord", "budget"): "Tax and fee changes land on your property bill",
    ("hotel", "short_term"): "Short-term rental rules change your competition",
    ("hotel", "heritage"): "Heritage rules decide what you may change on your facade",
    ("hotel", "roadworks"): "Works nearby reach taxis, coaches and guests' first impression",
    ("resident", "trees"): "Trees and parks are the quiet part of living somewhere",
}


def fold(s):
    """Lowercase without accents: 'Brīvības iela' -> 'brivibas iela', 'Saint-Denis' -> 'saint-denis'."""
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


STREET_WORDS = r"(rue|avenue|av\.|boulevard|boul\.|bd|chemin|ch\.|place|côte|cote|rang|ruelle|parc|street|st\.?|road|iela|ielā|gatve|gatvē|bulvāris|bulvārī|laukums|laukumā|prospekts|dambis|krastmala)"


def find_place(city, text):
    """Best gazetteer match for typed text ('4520 rue Saint-Denis', 'Miera iela 15'): dict or None.
    The civic number nudges the point a little along the street so two addresses on one street don't stack."""
    q = fold(text)
    if not q:
        return None
    best, score = None, 0
    for p in app_tables.places.search(city=city):
        key = p["key"] or fold(p["name"])
        core = re.sub(r"^\b%s\b\s*" % STREET_WORDS, "", key).strip() or key
        core = re.sub(r"\s*\b%s\b$" % STREET_WORDS, "", core).strip() or key
        sc = 0
        if key in q:
            sc = len(key) + 10
        elif core and core in q:
            sc = len(core)
        if sc > score:
            best, score = p, sc
    if best is None or score < 4:
        return None
    num = re.search(r"\b(\d{1,5})\b", q)
    nudge = (int(num.group(1)) % 97 - 48) / 48.0 * 0.0012 if num else 0.0
    return {"name": best["name"], "lat": round(best["lat"] + nudge * 0.6, 6), "lng": round(best["lng"] + nudge, 6),
            "borough": best["borough"] or ""}


def meta():
    return {
        "cities": [{"key": k, "label": v} for k, v in CITIES.items()],
        "topics": [{"key": k, "label": v} for k, v in TOPICS],
        "roles": [{"key": r[0], "label": r[1], "topics": r[2], "partner": r[3], "partner_url": r[4]} for r in ROLES],
        "radii": RADII,
        "levels": [{"key": k, "label": v} for k, v in LEVELS],
        "kinds": [{"key": k, "label": v} for k, v in KINDS],
    }


@anvil.server.callable
def get_meta():
    """Cities, topics, roles, radii, levels: the lists the pages and dialogs need (public, no data)."""
    return meta()
