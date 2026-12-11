"""The reader: turns a council paper (pasted text, French / Latvian / English) into findings.

Two passes:
  1. Rules (always): split the paper into agenda items, find each item's topic (keywords in three languages), the street
     (the gazetteer), dates (deadline / hearing), the status, and the sentence to highlight.
  2. Claude (when the App Secret `anthropic_api_key` exists): one Messages API call per paper rewrites each item as a
     plain-English title, summary and "what you can do", and drops procedural items. Without the key, or if the call
     fails, the rules' own wording is used, so the reader always works.

Admins use it from the Clerk's desk (#desk): read_paper() shows the drafts, publish_paper() enters them into the record
and matches them against every watch.
"""
import datetime as dt
import json
import re

import anvil.http
import anvil.secrets
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G
from . import Docket
from . import Record as R

MODEL = "claude-opus-5-5"
API_URL = "https://api.anthropic.com/v1/messages"

# keywords per topic, folded (no accents, lower case): French, English, Latvian
KEYWORDS = {
    "terraces": ["terrasse", "cafe-terrasse", "placottoir", "terrace", "sidewalk cafe", "ara terase", "vasaras kafejnic",
                 "terase", "patio"],
    "liquor": ["permis d'alcool", "alcool", "racj", "bar ", "liquor", "late-night", "heures d'ouverture", "alkohol",
               "darba laik", "naktsklub"],
    "roadworks": ["travaux", "chantier", "entrave", "fermeture de rue", "reconstruction de la chaussee", "aqueduc",
                  "roadworks", "street works", "closure", "remontdarb", "ielas slegsan", "rekonstrukcij", "satiksmes ierobezo"],
    "short_term": ["location courte duree", "hebergement touristique", "airbnb", "short-term", "short term rental",
                   "isterm", "tuuristu mitekl", "viesu nam", "citq"],
    "heritage": ["patrimoine", "piia", "facade", "site patrimonial", "heritage", "kulturas piemineklis", "aizsardzibas zon",
                 "vesturisk", "fasad"],
    "trees": ["arbre", "abattage", "parc ", "espace vert", "tree", "park", "koku", "koks", "zalumvei", "skvers", "apstadijum"],
    "noise": ["bruit", "evenement", "festival", "spectacle", "noise", "event", "troksn", "pasakum", "koncert"],
    "budget": ["budget", "taxe", "tarif", "taux", "fiscal", "tax", "nodokl", "budzet", "nodev"],
    "housing": ["logement", "locataire", "salubrite", "registre des loyers", "housing", "tenant", "rent ", "dzivokl",
                "irniek", "ires ", "dzivojam"],
    "transit": ["stationnement", "piste cyclable", "vignette", "sens unique", "parking", "bike lane", "bus", "stavviet",
                "velojosl", "sabiedriska transport", "tramvaj", "autostavviet"],
    "zoning": ["zonage", "derogation mineure", "usage conditionnel", "plan d'urbanisme", "rezoning", "zoning",
               "lokalplanojum", "detalplanojum", "teritorijas planojum", "zonejum", "atlauta izmantosan"],
    "permits": ["permis de construction", "permis de transformation", "permis de demolition", "agrandissement",
                "building permit", "demolition", "renovation", "buvatlauj", "buvniecib", "nojauksan", "parbuv", "jaunbuv"],
}
STATUS_WORDS = [
    ("refused", ["refus", "refuse", "rejected", "atteik", "noraid"]),
    ("granted", ["accorde", "approuve", "granted", "approved", "izsniegt", "apstiprin", "atlaut"]),
    ("adopted", ["adopte", "adopted", "pienem"]),
    ("scheduled", ["aura lieu", "will be held", "notiks", "sera tenue"]),
    ("proposed", ["projet de reglement", "propose", "proposed", "projekt", "ierosin", "avis de motion"]),
    ("under_review", ["etude", "analyse", "under review", "izskat", "vertesan"]),
    ("requested", ["demande", "request", "application", "iesniegum", "pieteikum", "lugum"]),
]
DEADLINE_WORDS = ["avant le", "jusqu", "au plus tard", "before", "until", "no later", "lidz", "termins", "deadline", "commentaires"]
HEARING_WORDS = ["seance", "assemblee", "consultation publique", "audience", "hearing", "meeting", "sede", "sanaksm",
                 "apspriesan", "vote"]
FR_MONTHS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre", "decembre"]
EN_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
LV_MONTHS = ["janvar", "februar", "mart", "april", "maij", "jun", "jul", "august", "septembr", "oktobr", "novembr", "decembr"]

ITEM_START = re.compile(r"(?m)^\s*(?:(?:article|point|item|punkts)\s+)?(\d{1,3}(?:\.\d{1,3}){0,2})\s*(?:\.|\)|-|:|punkts)?\s+(?=\S)",
                        re.I)


def split_items(text):
    """Agenda items: numbered lines start one ('20.03 - ...', '12. punkts ...'); otherwise blank-line paragraphs."""
    text = (text or "").replace("\r\n", "\n")
    starts = [m.start() for m in ITEM_START.finditer(text)]
    if len(starts) >= 2:
        parts = [text[a:b] for a, b in zip(starts, starts[1:] + [len(text)])]
        head = text[:starts[0]]
    else:
        parts = re.split(r"\n\s*\n", text)
        head = ""
    items = [re.sub(r"\s+", " ", p).strip() for p in parts]
    return head.strip(), [p for p in items if len(p) >= 60]


def sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.!?;])\s+(?=[A-ZÀ-ÝĀ-Ž0-9«\"])", s) if x.strip()]


def topic_of(item):
    f = G.fold(item)
    best, score = None, 0
    for topic, words in KEYWORDS.items():
        sc = sum(f.count(w) for w in words)
        if sc > score:
            best, score = topic, sc
    return best


def status_of(item):
    f = G.fold(item)
    for status, words in STATUS_WORDS:
        if any(w in f for w in words):
            return status
    return "under_review"


def _dates(s):
    """Dates in a sentence: ISO, 15.01.2027, '15 janvier 2027', 'January 15, 2027', '2027. gada 15. janvārī'."""
    f = G.fold(s)
    out = []
    for m in re.finditer(r"\b(20\d\d)-(\d\d)-(\d\d)\b", f):
        out.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r"\b(\d{1,2})\.(\d{1,2})\.(20\d\d)\b", f):
        out.append((int(m.group(3)), int(m.group(2)), int(m.group(1))))
    for m in re.finditer(r"\b(\d{1,2})(?:er)? (%s) (20\d\d)\b" % "|".join(FR_MONTHS), f):
        out.append((int(m.group(3)), FR_MONTHS.index(m.group(2)) + 1, int(m.group(1))))
    for m in re.finditer(r"\b(%s) (\d{1,2}),? (20\d\d)\b" % "|".join(EN_MONTHS), f):
        out.append((int(m.group(3)), EN_MONTHS.index(m.group(1)) + 1, int(m.group(2))))
    for m in re.finditer(r"\b(20\d\d)\. gada (\d{1,2})\. (%s)\w*" % "|".join(LV_MONTHS), f):
        out.append((int(m.group(1)), LV_MONTHS.index(m.group(3)) + 1, int(m.group(2))))
    res = []
    for y, mo, d in out:
        try:
            res.append(dt.date(y, mo, d))
        except ValueError:
            pass
    return res


def dates_of(item):
    deadline = hearing = None
    for s in sentences(item):
        f = G.fold(s)
        ds = _dates(s)
        if not ds:
            continue
        if deadline is None and any(w in f for w in DEADLINE_WORDS):
            deadline = ds[0]
        elif hearing is None and any(w in f for w in HEARING_WORDS):
            hearing = ds[0]
    return deadline, hearing


def hit_of(item, topic, place):
    """The sentence a reader should see highlighted: the one naming the street or the topic's keyword."""
    best = None
    for s in sentences(item):
        f = G.fold(s)
        if place and G.fold(place["name"]) in f:
            best = s
            break
        if best is None and topic and any(w in f for w in KEYWORDS.get(topic, [])):
            best = s
    best = best or (sentences(item) or [item])[0]
    return best[:240]


def address_of(item, place):
    if not place:
        return ""
    f = G.fold(item)
    key = G.fold(place["name"])
    i = f.find(key)
    num = None
    if i >= 0:
        before = re.search(r"(\d{1,5}[a-z]?)\s*,?\s*$", f[max(0, i - 12):i])
        after = re.match(r"\s*,?\s*(\d{1,5}[a-z]?)\b", f[i + len(key):i + len(key) + 10])
        num = (before and before.group(1)) or (after and after.group(1))
    if not num:
        return place["name"]
    return ("%s %s" % (place["name"], num)) if G.fold(place["name"]).endswith(("iela", "gatve", "bulvaris", "laukums", "dambis")) \
        else ("%s %s" % (num, place["name"]))


def rule_title(topic, status, address):
    tl = G.TOPIC_LABEL.get(topic, "Council item")
    verb = {"requested": "requested", "proposed": "proposed", "adopted": "adopted", "granted": "granted",
            "refused": "refused", "scheduled": "scheduled", "under_review": "under review"}.get(status, "on the agenda")
    return ("%s %s at %s" % (tl, verb, address)) if address else ("%s %s" % (tl, verb))


def rule_summary(body, topic, status, address, deadline, hearing):
    tl = G.TOPIC_LABEL.get(topic, "council").lower()
    s = "The %s has a %s item %s%s." % (body or "council", tl, G.STATUS_LABEL.get(status, "listed").lower(),
                                         (" for " + address) if address else "")
    if deadline:
        s += " Written comments are accepted until %s." % deadline.isoformat()
    if hearing:
        s += " It is due to be heard on %s." % hearing.isoformat()
    return s + " Read the highlighted passage for the exact wording."


def rule_action(deadline, hearing, contact):
    if deadline:
        return "Write to %s before %s if you want your view on file." % (contact or "the clerk", deadline.isoformat())
    if hearing:
        return "Attend the meeting on %s or write to %s beforehand." % (hearing.isoformat(), contact or "the clerk")
    return "Nothing to do unless it concerns you; it stays in your record."


def draft_items(meta, text):
    """The rules' drafts for one paper (list of dicts, JSON-ready)."""
    city = meta["city"]
    head, items = split_items(text)
    drafts = []
    for i, item in enumerate(items):
        topic = topic_of(item)
        place = G.find_place(city, item)
        if not topic and not place:
            continue
        topic = topic or "zoning"
        status = status_of(item)
        deadline, hearing = dates_of(item)
        address = address_of(item, place)
        hit = hit_of(item, topic, place)
        excerpt_sents = [s for s in sentences(item)]
        k = next((j for j, s in enumerate(excerpt_sents) if hit.startswith(s[:60])), 0)
        excerpt = " ".join(excerpt_sents[max(0, k - 1):k + 2])[:700]
        if hit not in excerpt:
            excerpt = hit
        contact = meta.get("body") or ""
        drafts.append({"index": i, "keep": True, "topic": topic, "topic_label": G.TOPIC_LABEL.get(topic, topic),
                       "status": status, "address": address, "borough": place["borough"] if place else "",
                       "lat": place["lat"] if place else None, "lng": place["lng"] if place else None,
                       "located": bool(place), "title": rule_title(topic, status, address),
                       "summary": rule_summary(meta.get("body"), topic, status, address, deadline, hearing),
                       "action": rule_action(deadline, hearing, contact), "contact": contact,
                       "excerpt": excerpt, "hit": hit, "deadline": C.iso(deadline), "hearing": C.iso(hearing),
                       "facts": [], "item": item[:1200], "by": "rules"})
    return drafts


def _api_key():
    try:
        return anvil.secrets.get_secret("anthropic_api_key")
    except Exception:
        return None


SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["items"],
    "properties": {"items": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["index", "keep", "title", "summary", "action", "facts"],
        "properties": {
            "index": {"type": "integer"}, "keep": {"type": "boolean"},
            "title": {"type": "string"}, "summary": {"type": "string"}, "action": {"type": "string"},
            "facts": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                 "required": ["label", "value"],
                                                 "properties": {"label": {"type": "string"}, "value": {"type": "string"}}}}}}}},
}
SYSTEM = ("You read municipal council papers (minutes, agendas, permit registers, bylaws, public notices) for residents and "
          "small business owners. For each numbered item you get, write in plain English: a title under 90 characters that "
          "says what is happening and where; a 2-3 sentence summary with the concrete numbers from the item and what it means "
          "for neighbours; an action sentence saying exactly what a neighbour can do (who to write to, by when) or that nothing "
          "is needed; 2-5 short facts (label/value, e.g. Applicant, Seats, Lot, Hours). Set keep=false for purely procedural "
          "items (adoption of the agenda, minutes of a previous meeting, opening and closing). Never invent facts that are "
          "not in the item. No dashes as punctuation.")


def claude_pass(meta, drafts):
    """Rewrite the drafts with Claude. Returns (drafts, note). Never raises: the rules' drafts stay if anything fails."""
    key = _api_key()
    if not key or not drafts:
        return drafts, "rules"
    lines = ["Paper: %s (%s, %s, %s)" % (meta.get("title"), meta.get("body"), G.CITIES.get(meta["city"]), meta.get("published"))]
    for d in drafts:
        lines.append("\n[item %d] topic guess: %s; place: %s; deadline: %s; hearing: %s\n%s" % (
            d["index"], d["topic"], d["address"] or "unknown", d["deadline"] or "none", d["hearing"] or "none", d["item"]))
    body = {"model": MODEL, "max_tokens": 16000, "system": SYSTEM,
            "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            "fallbacks": "default",
            "messages": [{"role": "user", "content": "\n".join(lines)}]}
    headers = {"x-api-key": key, "anthropic-version": "2026-10-21", "content-type": "application/json",
               "anthropic-beta": "server-side-fallback-2026-07-01"}
    try:
        try:
            resp = anvil.http.request(API_URL, method="POST", data=body, headers=headers, json=True, timeout=240)
        except anvil.http.HttpError as e:
            if getattr(e, "status", None) != 400:
                raise
            body.pop("fallbacks", None)  # an account without the fallback beta: ask once more without it
            headers.pop("anthropic-beta", None)
            resp = anvil.http.request(API_URL, method="POST", data=body, headers=headers, json=True, timeout=240)
        if not isinstance(resp, dict) or resp.get("stop_reason") in ("refusal", "max_tokens"):
            return drafts, "rules (Claude stopped: %s)" % (resp.get("stop_reason") if isinstance(resp, dict) else "no reply")
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        out = json.loads(text)
        by_index = {int(x["index"]): x for x in out.get("items", [])}
        for d in drafts:
            x = by_index.get(d["index"])
            if not x:
                continue
            d["keep"] = bool(x.get("keep", True))
            d["title"] = C.text(x.get("title"), 140) or d["title"]
            d["summary"] = C.text(x.get("summary"), 900) or d["summary"]
            d["action"] = C.text(x.get("action"), 400) or d["action"]
            d["facts"] = [[C.text(f.get("label"), 40), C.text(f.get("value"), 120)] for f in x.get("facts", [])][:5]
            d["by"] = "claude"
        return drafts, "claude"
    except Exception as e:
        try:
            from . import AppStatus
            AppStatus.log_server_error("Reader.claude_pass", e)
        except Exception:
            pass
        return drafts, "rules (Claude unavailable: %s)" % type(e).__name__


def _meta(meta):
    meta = meta if isinstance(meta, dict) else {}
    city = meta.get("city")
    if city not in G.CITIES:
        return None, "Pick the city the paper comes from."
    title = C.text(meta.get("title"), 200)
    if len(title) < 4:
        return None, "Give the paper its title, as printed."
    body = C.text(meta.get("body"), 120)
    if len(body) < 3:
        return None, "Say which body published it (council, borough, committee)."
    kind = meta.get("kind") if meta.get("kind") in G.KIND_LABEL else "minutes"
    try:
        published = dt.date.fromisoformat(str(meta.get("published"))[:10])
    except ValueError:
        published = C.now().date()
    try:
        pages = max(1, min(5000, int(meta.get("pages") or 1)))
    except (TypeError, ValueError):
        pages = 1
    src = C.text(meta.get("source_url"), 400)
    if src and not re.match(r"^https?://", src):
        return None, "The source link must start with http:// or https://."
    return {"city": city, "title": title, "title_en": C.text(meta.get("title_en"), 200), "body": body, "kind": kind,
            "published": published.isoformat(), "pages": pages, "source_url": src,
            "lang": meta.get("lang") if meta.get("lang") in ("fr", "lv", "en") else ("fr" if city == "mtl" else "lv")}, None


@anvil.server.callable(require_user=True)
def reader_status():
    C.require_admin()
    return {"claude": bool(_api_key()), "model": MODEL}


@anvil.server.callable(require_user=True)
def read_paper(meta, text):
    """Read a paper and return the drafts (nothing is saved yet)."""
    C.require_admin()
    m, err = _meta(meta)
    if err:
        return C.fail(err)
    text = C.text(text, 200000, multiline=True)
    if len(text) < 80:
        return C.fail("Paste the paper's text (at least a few agenda items).")
    drafts = draft_items(m, text)
    if not drafts:
        return C.fail("The reader found no items about a place or a topic in this text.")
    drafts, by = claude_pass(m, drafts)
    head, items = split_items(text)
    return C.ok(drafts=drafts, items=len(items), by=by)


def _next_ref(city):
    prefix = "HT-%s-" % city.upper()
    n = int(C.get_setting("ref_" + city, 5000) or 5000) + 1
    while app_tables.findings.get(ref="%s%04d" % (prefix, n)) is not None:
        n += 1
    C.set_setting("ref_" + city, n)
    return "%s%04d" % (prefix, n)


def add_finding(paper, d, is_demo=False):
    """One finding into the record (used by publish_paper and the demo loader)."""
    def day(v):
        if not v:
            return None
        if isinstance(v, dt.date):
            return v
        try:
            return dt.date.fromisoformat(str(v)[:10])
        except ValueError:
            return None
    lat, lng = d.get("lat"), d.get("lng")
    f = app_tables.findings.add_row(
        paper=paper, city=paper["city"], ref=d.get("ref") or _next_ref(paper["city"]), title=C.text(d.get("title"), 160),
        summary=C.text(d.get("summary"), 1200, multiline=True), topic=d.get("topic") if d.get("topic") in G.TOPIC_LABEL else "zoning",
        status=d.get("status") if d.get("status") in G.STATUS_LABEL else "under_review",
        address=C.text(d.get("address"), 160), lat=float(lat) if lat is not None else None,
        lng=float(lng) if lng is not None else None, borough=C.text(d.get("borough"), 80),
        page=int(d.get("page") or 1), excerpt=C.text(d.get("excerpt"), 1500, multiline=True), hit=C.text(d.get("hit"), 400),
        facts=[[str(a), str(b)] for a, b in (d.get("facts") or [])][:6], hearing=day(d.get("hearing")),
        deadline=day(d.get("deadline")), action=C.text(d.get("action"), 600), contact=C.text(d.get("contact"), 160),
        published=paper["published"], created=C.now(), is_demo=is_demo)
    f["search"] = R.search_text(f)
    return f


@anvil.server.callable(require_user=True)
def publish_paper(meta, text, drafts):
    """Enter a paper and the kept drafts into the record, then judge each new finding against every watch."""
    C.require_admin()
    m, err = _meta(meta)
    if err:
        return C.fail(err)
    keep = [d for d in (drafts or []) if isinstance(d, dict) and d.get("keep")]
    if not keep:
        return C.fail("Keep at least one finding (tick it) before entering the paper into the record.")
    p = app_tables.papers.add_row(city=m["city"], body=m["body"], kind=m["kind"], title=m["title"], title_en=m["title_en"],
                                  published=dt.date.fromisoformat(m["published"]), pages=m["pages"],
                                  source_url=m["source_url"], lang=m["lang"], text=C.text(text, 200000, multiline=True),
                                  reader=keep[0].get("by") or "rules", findings_count=len(keep), created=C.now(),
                                  key="", is_demo=False)
    notices = 0
    for i, d in enumerate(keep):
        d = dict(d)
        d.setdefault("page", max(1, int(m["pages"] * (i + 1) / (len(keep) + 1))))
        f = add_finding(p, d)
        notices += Docket.match_finding(f)
    return C.ok(paper=R.paper_brief(p), findings=len(keep), notices=notices)


@anvil.server.callable(require_user=True)
def list_papers_admin():
    C.require_admin()
    return {"papers": [R.paper_brief(p) for p in app_tables.papers.search(tables.order_by("published", ascending=False))]}


@anvil.server.callable(require_user=True)
def delete_paper(paper_id):
    C.require_admin()
    p = C.row_by_id(app_tables.papers, paper_id)
    if p is None:
        return C.ok()
    for f in app_tables.findings.search(paper=p):
        for n in app_tables.notices.search(finding=f):
            n.delete()
        f.delete()
    p.delete()
    return C.ok()
