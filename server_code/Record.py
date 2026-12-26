"""The public record: every finding and paper, searchable by anyone (council papers are public documents).

Callables here are public: the landing counters, the Record search, a case, a paper, the map and the hearings
calendar. A signed-in person also gets their own notice on a case (why it reaches them, saved, notes).
"""
import datetime as dt
import re

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Gazette as G
from . import Sources as S
from . import DemoData


def today():
    return C.now().date()


def days_until(d):
    if d is None:
        return None
    return (d - today()).days


def deadline_text(d):
    n = days_until(d)
    if n is None:
        return ""
    if n < 0:
        return "Comments closed"
    if n == 0:
        return "Comments close today"
    if n == 1:
        return "Comments close tomorrow"
    return "Comments close in %d days" % n


def hearing_text(d):
    n = days_until(d)
    if n is None:
        return ""
    if n < 0:
        return "Heard %s" % C.iso(d)
    if n == 0:
        return "Hearing today"
    if n == 1:
        return "Hearing tomorrow"
    return "Hearing in %d days" % n


def find_case(case_id):
    """A finding by its row id or by its reference (HT-MTL-0417). References are what we print: they survive a demo reload."""
    if isinstance(case_id, str) and re.match(r"^HT-[A-Z]{3}-\d{1,8}$", case_id):
        return app_tables.findings.get(ref=case_id)
    return C.row_by_id(app_tables.findings, case_id)


def paper_brief(p):
    if p is None:
        return None
    return {"id": p.get_id(), "title": p["title"] or "", "title_en": p["title_en"] or "", "body": p["body"] or "",
            "kind": p["kind"] or "", "kind_label": G.KIND_LABEL.get(p["kind"], p["kind"] or ""),
            "city": p["city"], "city_label": G.CITIES.get(p["city"], p["city"]),
            "published": C.iso(p["published"]), "pages": int(p["pages"] or 0),
            "findings": int(p["findings_count"] or 0), "demo": bool(p["is_demo"]),
            "source_url": p["source_url"] or "", "lang": p["lang"] or ""}


def finding_brief(f):
    d = f["deadline"]
    h = f["hearing"]
    return {"id": f.get_id(), "ref": f["ref"] or "", "title": f["title"] or "", "summary": f["summary"] or "",
            "topic": f["topic"], "topic_label": G.TOPIC_LABEL.get(f["topic"], f["topic"] or ""),
            "status": f["status"] or "", "status_label": G.STATUS_LABEL.get(f["status"], f["status"] or ""),
            "city": f["city"], "city_label": G.CITIES.get(f["city"], f["city"]),
            "address": f["address"] or "", "borough": f["borough"] or "",
            "lat": f["lat"], "lng": f["lng"], "published": C.iso(f["published"]),
            "deadline": C.iso(d), "deadline_text": deadline_text(d), "deadline_days": days_until(d),
            "hearing": C.iso(h), "hearing_text": hearing_text(h), "hearing_days": days_until(h),
            "demo": bool(f["is_demo"]), "source": S.source_of(f, f["paper"])}


def finding_full(f):
    out = finding_brief(f)
    facts = f["facts"] or []
    out.update({"excerpt": f["excerpt"] or "", "hit": f["hit"] or "", "page": int(f["page"] or 0),
                "facts": [{"label": str(a), "value": str(b)} for a, b in facts if a],
                "deadline_line": S.date_sentence(f, f["deadline"], f["paper"]) if f["deadline"] else "",
                "hearing_line": S.date_sentence(f, f["hearing"], f["paper"]) if f["hearing"] else "",
                "numbers": S.file_numbers(f), "action": f["action"] or "", "contact": f["contact"] or "", "paper": paper_brief(f["paper"])})
    ex, hit = out["excerpt"], out["hit"]
    i = ex.find(hit) if hit else -1
    out["ex_before"], out["ex_hit"], out["ex_after"] = (ex[:i], hit, ex[i + len(hit):]) if i >= 0 else (ex, "", "")
    return out


def search_text(f):
    p = f["paper"]
    parts = [f["ref"], f["title"], f["summary"], f["address"], f["borough"], f["excerpt"],
             G.TOPIC_LABEL.get(f["topic"], ""), p["body"] if p else "", p["title"] if p else ""]
    return G.fold(" ".join([x for x in parts if x]))


@anvil.server.callable
def get_stats():
    """Landing-page counters: pages read, papers, findings, per city."""
    DemoData.ensure_loaded()
    papers = list(app_tables.papers.search())
    out = {"pages": sum(int(p["pages"] or 0) for p in papers), "papers": len(papers),
           "findings": len(app_tables.findings.search()), "cities": {},
           "real_pages": sum(int(p["pages"] or 0) for p in papers if not p["is_demo"])}   # the page shows only these: examples were never "read"
    for k, label in G.CITIES.items():
        mine = [p for p in papers if p["city"] == k]
        out["cities"][k] = {"label": label, "pages": sum(int(p["pages"] or 0) for p in mine), "papers": len(mine)}
    return out


@anvil.server.callable
def get_record(city="", query="", topic="", tab="findings", limit=30):
    """The Record: findings (or papers) for a city, newest first, filtered by words and topic."""
    DemoData.ensure_loaded()
    city = city if city in G.CITIES else ""
    topic = topic if topic in G.TOPIC_LABEL else ""
    words = [w for w in re.split(r"\s+", G.fold(C.text(query, 120))) if len(w) > 1]
    try:
        limit = max(10, min(200, int(limit)))
    except (TypeError, ValueError):
        limit = 30
    if tab == "papers":
        rows = [p for p in app_tables.papers.search(tables.order_by("published", ascending=False))
                if (not city or p["city"] == city)]
        if words:
            rows = [p for p in rows if all(w in G.fold(" ".join([p["title"] or "", p["title_en"] or "", p["body"] or ""]))
                                           for w in words)]
        return {"tab": "papers", "papers": [paper_brief(p) for p in rows[:limit]], "total": len(rows), "findings": []}
    kw = {}
    if city:
        kw["city"] = city
    if topic:
        kw["topic"] = topic
    rows = list(app_tables.findings.search(tables.order_by("published", ascending=False), **kw))
    if words:
        rows = [f for f in rows if all(w in (f["search"] or search_text(f)) for w in words)]
    return {"tab": "findings", "findings": [finding_brief(f) for f in rows[:limit]], "total": len(rows), "papers": []}


def _mine(f):
    me = C.me()
    if me is None:
        return None
    best = None
    for n in app_tables.notices.search(user=me, finding=f):
        if best is None or G.LEVEL_RANK.get(n["level"], 9) < G.LEVEL_RANK.get(best["level"], 9):
            best = n
    if best is None:
        return {"notice_id": None, "watching": len(app_tables.watches.search(user=me)) > 0}
    w = best["watch"]
    return {"notice_id": best.get_id(), "level": best["level"], "level_label": G.LEVEL_LABEL.get(best["level"], ""),
            "reasons": list(best["reasons"] or []), "saved": bool(best["saved"]), "read": bool(best["read"]),
            "note": best["note"] or "", "watch_name": w["name"] if w else "", "watching": True}


@anvil.server.callable
def get_case(finding_id):
    """One finding in full: the record excerpt, exhibits, what you can do, nearby findings, and (signed in) your notice."""
    f = find_case(finding_id)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    me = C.me()
    mine = _mine(f)
    if mine and mine.get("notice_id") and not mine.get("read"):
        n = C.row_by_id(app_tables.notices, mine["notice_id"])
        if n is not None and n["user"] == me:
            n["read"] = True
    near = []
    rows = list(app_tables.findings.search(city=f["city"]))
    for o in rows:
        if o == f:
            continue
        d = G.distance_m(f["lat"], f["lng"], o["lat"], o["lng"])
        if d is not None and d <= 600:
            b = finding_brief(o)
            b["distance_text"] = G.distance_text(d)
            b["_d"] = d
            near.append(b)
    near.sort(key=lambda x: x["_d"])
    for b in near:
        b.pop("_d", None)
    from . import Follow, HowTo, Misreadings
    return C.ok(case=finding_full(f), mine=mine, near=near[:5], trail=Follow.trail(f, rows), following=Follow.is_following(me, f["ref"]),
                corrections=Misreadings.for_ref(f["ref"]), howto=HowTo.for_finding(f))


@anvil.server.callable
def get_paper(paper_id):
    p = C.row_by_id(app_tables.papers, paper_id)
    if p is None:
        return C.fail("That paper isn't in the record any more.")
    rows = sorted(app_tables.findings.search(paper=p), key=lambda f: int(f["page"] or 0))
    out = paper_brief(p)
    text = p["text"] or ""
    out["text_preview"] = text[:1800]
    out["text_more"] = len(text) > 1800
    out["text_chars"] = len(text)
    return C.ok(paper=out, findings=[dict(finding_brief(f), page=int(f["page"] or 0)) for f in rows])


@anvil.server.callable
def get_map(city="mtl"):
    """Pins for the map: every finding in the city, plus the signed-in person's watches (circles) and levels."""
    DemoData.ensure_loaded()
    city = city if city in G.CITIES else "mtl"
    me = C.me()
    levels = {}
    watches = []
    if me is not None:
        for n in app_tables.notices.search(user=me):
            f = n["finding"]
            if f is None:
                continue
            k = f.get_id()
            if k not in levels or G.LEVEL_RANK.get(n["level"], 9) < G.LEVEL_RANK.get(levels[k], 9):
                levels[k] = n["level"]
        watches = [{"name": w["name"], "lat": w["lat"], "lng": w["lng"], "radius": w["radius"]}
                   for w in app_tables.watches.search(user=me, city=city) if w["active"] is not False]
    pins = []
    for f in app_tables.findings.search(city=city):
        if f["lat"] is None:
            continue
        starts, ends, line = S.work_dates(f)
        pins.append({"id": f.get_id(), "lat": f["lat"], "lng": f["lng"], "title": f["title"], "ref": f["ref"],
                     "address": f["address"] or "", "topic": f["topic"], "topic_label": G.TOPIC_LABEL.get(f["topic"], ""),
                     "level": levels.get(f.get_id(), ""), "filed": C.iso(f["published"]), "status": f["status"] or "",
                     "status_label": G.STATUS_LABEL.get(f["status"], ""), "starts": C.iso(starts), "ends": C.iso(ends),
                     "dates_line": line, "numbers": S.file_numbers(f), "demo": bool(f["is_demo"]), "source": S.source_of(f, f["paper"])})
    lat, lng = G.CITY_CENTRE[city]
    return {"city": city, "center": [lat, lng], "pins": pins, "watches": watches,
            "signed_in": me is not None, "today": C.iso(today())}


@anvil.server.callable
def get_hearings(city="", mine=False, days=120):
    """Upcoming hearings and comment deadlines (the court calendar), soonest first."""
    DemoData.ensure_loaded()
    city = city if city in G.CITIES else ""
    me = C.me()
    only = None
    if mine and me is not None:
        only = set()
        for n in app_tables.notices.search(user=me):
            if n["finding"] is not None:
                only.add(n["finding"].get_id())
    start, end = today(), today() + dt.timedelta(days=max(7, min(365, int(days or 120))))
    events = []
    kw = {"city": city} if city else {}
    for f in app_tables.findings.search(**kw):
        if only is not None and f.get_id() not in only:
            continue
        for kind, d in (("deadline", f["deadline"]), ("hearing", f["hearing"])):
            if d is None or d < start or d > end:
                continue
            b = finding_brief(f)
            events.append({"kind": kind, "label": "Comments close" if kind == "deadline" else "Hearing",
                           "date": C.iso(d), "days": (d - start).days, "finding_id": b["id"], "ref": b["ref"],
                           "title": b["title"], "address": b["address"], "city_label": b["city_label"],
                           "topic_label": b["topic_label"], "body": f["paper"]["body"] if f["paper"] else "",
                           "contact": f["contact"] or "", "key": "%s-%s" % (kind, b["id"]), "demo": b["demo"], "source": b["source"],
                           "line": S.date_sentence(f, d, f["paper"])})
    events.sort(key=lambda e: (e["date"], e["kind"]))
    return {"events": events[:200], "signed_in": me is not None}


def _ics_escape(s):
    return (s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold_line(line):
    """Calendar files allow 75 bytes a line; longer ones continue after a line break and a space."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode("utf-8")) > (74 if out else 75):
            out.append(cur)
            cur = ""
        cur += ch
    out.append(cur)
    return "\r\n ".join(out)


def ics_of(findings, name="HappenTown"):
    """(calendar text, how many dates): the comment deadlines and hearings of these findings as all-day events. Each event
    carries its source: sentence, paper, page and link. Used by one case, by your watches' file and by the subscription."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//HappenTown//Record//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "X-WR-CALNAME:" + _ics_escape(name)]
    stamp = C.now().strftime("%Y%m%dT%H%M%SZ")
    n = 0
    for f in findings:
        p = f["paper"]
        src = S.source_of(f, p)
        for kind, d in (("Comments close", f["deadline"]), ("Hearing", f["hearing"])):
            if d is None:
                continue
            n += 1
            said = S.date_sentence(f, d, p)
            about = [f["ref"] or "", f["address"] or "", f["action"] or "",
                     "Who to write to: %s" % f["contact"] if f["contact"] else "",
                     "The paper says: %s" % (said or src["sentence"]),
                     "" if said else "The sentence with this date isn't in the quoted passage: check the paper.",
                     "Source: %s, %s, %s" % (src["body"], src["paper"], src["page_text"]), src["url"],
                     "HappenTown reads the papers; the official paper decides. Check the date there."]
            demo = "[Fictional example] " if f["is_demo"] else ""
            lines += ["BEGIN:VEVENT", "UID:%s-%s@happentown" % (f["ref"], "deadline" if kind == "Comments close" else "hearing"),
                      "DTSTAMP:" + stamp, "DTSTART;VALUE=DATE:" + d.strftime("%Y%m%d"),
                      "DTEND;VALUE=DATE:" + (d + dt.timedelta(days=1)).strftime("%Y%m%d"),
                      "SUMMARY:" + _ics_escape("%s%s: %s" % (demo, kind, f["title"])),
                      "DESCRIPTION:" + _ics_escape("\n".join(x for x in about if x)),
                      "LOCATION:" + _ics_escape(f["address"] or ""), "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold_line(x) for x in lines) + "\r\n", n


@anvil.server.callable
def case_ics(finding_id):
    """An .ics calendar file (text) with the case's hearing and comment deadline as all-day events."""
    f = find_case(finding_id)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    text, n = ics_of([f])
    if not n:
        return C.fail("This case has no hearing or deadline to add.")
    return C.ok(ics=text, filename="%s.ics" % (f["ref"] or "case"))


LETTERS = {
    "en": ("To: {contact}\nRe: {ref}, {title}\nAddress concerned: {address}\n\nDear Sir or Madam,\n\n"
           "I am writing about the file above, which I found in the {body} papers published on {published}.\n\n"
           "{position}\n\nMy reasons:\n- \n- \n\nI ask that my comments be added to the file before the deadline{deadline} "
           "and that I be told of the decision.\n\nYours faithfully,\n{name}\n{watch}"),
    "fr": ("À : {contact}\nObjet : {ref}, {title}\nAdresse visée : {address}\n\nMadame, Monsieur,\n\n"
           "Je vous écris au sujet du dossier ci-dessus, paru dans les documents de l'instance « {body} » publiés le {published}.\n\n"
           "{position}\n\nMes motifs :\n- \n- \n\nJe vous demande de verser mes commentaires au dossier avant l'échéance{deadline} "
           "et de m'informer de la décision.\n\nVeuillez agréer mes salutations distinguées,\n{name}\n{watch}"),
    "lv": ("Adresāts: {contact}\nPar: {ref}, {title}\nAdrese: {address}\n\nLabdien!\n\n"
           "Rakstu par iepriekš minēto lietu, kas publicēta dokumentos ({body}) {published}.\n\n"
           "{position}\n\nMani argumenti:\n- \n- \n\nLūdzu pievienot manus komentārus lietai līdz termiņam{deadline} "
           "un informēt mani par pieņemto lēmumu.\n\nAr cieņu,\n{name}\n{watch}"),
}
SOURCE_LINE = {
    "en": "Source: {paper}, p. {page}: \"{sentence}\" {url}\nHappenTown reference: {ref}",
    "fr": "Source : {paper}, p. {page} : « {sentence} » {url}\nRéférence HappenTown : {ref}",
    "lv": "Avots: {paper}, {page}. lpp.: \"{sentence}\" {url}\nHappenTown atsauce: {ref}",
}
DEMO_LINE = {"en": "FICTIONAL EXAMPLE. Do not send: this file does not exist.", "fr": "EXEMPLE FICTIF. Ne pas envoyer : ce dossier n'existe pas.",
             "lv": "IZDOMĀTS PIEMĒRS. Nesūtīt: šādas lietas nav."}
POSITIONS = {
    "en": {"object": "I object to this request.", "support": "I support this request.",
           "question": "I would like more information before a decision is taken."},
    "fr": {"object": "Je m'oppose à cette demande.", "support": "J'appuie cette demande.",
           "question": "Je souhaite obtenir plus d'information avant qu'une décision soit prise."},
    "lv": {"object": "Es iebilstu pret šo ierosinājumu.", "support": "Es atbalstu šo ierosinājumu.",
           "question": "Pirms lēmuma pieņemšanas vēlos saņemt vairāk informācijas."},
}


@anvil.server.callable
def draft_letter(finding_id, lang="en", position="object"):
    """A letter to the clerk about a case, in English, French (Montréal) or Latvian (Riga), ready to edit and copy."""
    f = find_case(finding_id)
    if f is None:
        return C.fail("That case isn't in the record any more.")
    lang = lang if lang in LETTERS else "en"
    position = position if position in POSITIONS["en"] else "object"
    me = C.me()
    p = f["paper"]
    watch = ""
    if me is not None:
        for n in app_tables.notices.search(user=me, finding=f):
            if n["watch"] is not None:
                watch = n["watch"]["address"] or ""
                break
    d = f["deadline"]
    numbers = S.file_numbers(f)  # the city's own number when the paper prints one; our reference means nothing to a clerk
    text = LETTERS[lang].format(
        contact=f["contact"] or "", ref=numbers[0] if numbers else (p["title"] if p else ""), title=f["title"] or "", address=f["address"] or "",
        body=p["body"] if p else "", published=C.iso(p["published"]) if p else "",
        position=POSITIONS[lang][position], deadline=(" (%s)" % C.iso(d)) if d else "",
        name=C.typed_name(me), watch=watch)
    src = S.source_of(f, p)
    text += "\n\n" + SOURCE_LINE[lang].format(
        ref=f["ref"], paper=src["paper"], page=src["page"], sentence=src["sentence"], url=src["url"]).rstrip()
    if f["is_demo"]:
        text = "[%s]\n\n%s" % (DEMO_LINE[lang], text)
    return C.ok(text=text, lang=lang)
