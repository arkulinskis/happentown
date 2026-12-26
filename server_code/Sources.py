"""Where a claim comes from: the sentence, the page, the paper and its link, plus what can be read from the printed words.

    source_of(f, paper)     the box shown beside every summary (sentence, page, paper, date, link)
    date_sentence(f, day)   the sentence that prints this calendar day, or "" when the quoted passages don't hold it
    file_numbers(f)         official file numbers printed for this finding (only kinds that name ONE file)
    work_dates(f)           (start, end, sentence) of works or an event, only when both days are printed with a year
    address_key(f)          "4517 saint-denis" for "may be the same file"; "" without a civic number
Nothing here guesses: a sentence that can't be found is reported as not found.
"""
import datetime as dt
import re

from . import common as C
from . import Gazette as G

FR = ["janv", "fevr", "mars", "avr", "mai", "juin", "juil", "aout", "sept", "octo", "nove", "dece"]
LV = ["janv", "febr", "mart", "apri", "maij", "juni", "juli", "augu", "sept", "okto", "nove", "dece"]
EN = ["janu", "febr", "marc", "apri", "may", "june", "july", "augu", "sept", "octo", "nove", "dece"]
DECIDED = ("adopted", "granted", "refused")

# Numbers that name one file. A base bylaw (01-277) is quoted by hundreds of files, so it is never used to link two papers.
NUMBERS = [
    re.compile(r"(?<![\d-])1\d{9}(?![\d-])"),               # Montréal decision file (dossier décisionnel)
    re.compile(r"(?<![\w-])\d{2}-\d{3}-\d{1,3}(?![\w-])"),  # one amending bylaw: 01-279-88
    re.compile(r"(?<![\w-])P-\d{2}-\d{3}(?![\w-])"),        # one draft bylaw of the city: P-26-041
    re.compile(r"(?<![\w-])BIS-[A-Z]{2}-\d{3,}-\d{2,}(?![\w-])"),  # one Riga construction case
]


def split_sentences(text):
    """Rough sentences; a stop after a number ("11. janvāra") or a short abbreviation doesn't end one."""
    out, start = [], 0
    text = re.sub(r"\s+", " ", text or "").strip()
    for m in re.finditer(r"[.;!?] (?=[A-ZÀ-ÝĀ-Ž«“\"0-9])", text):
        before = text[start:m.start()]
        last = before.split(" ")[-1] if before else ""
        if m.group(0)[0] == "." and (re.fullmatch(r"\d{1,4}", last) or len(last) <= 3 and last.lower() not in ("est",)):
            continue
        out.append(text[start:m.start() + 1].strip())
        start = m.end()
    out.append(text[start:].strip())
    return [s for s in out if s]


def _names(month):
    return "(?:%s)" % "|".join(sorted({FR[month - 1], LV[month - 1], EN[month - 1]}))


def prints_date(sentence, day):
    """Is this calendar day printed here ("15 janvier 2027", "2027. gada 15. janvārī", "15.01.2027", "2027-01-15")?"""
    s = G.fold(sentence)
    if day.isoformat() in s or re.search(r"(?<!\d)0?%d\s?[./]\s?0?%d\s?[./]\s?%d(?!\d)" % (day.day, day.month, day.year), s):
        return True
    if not re.search(r"(?<!\d)%d(?!\d)" % day.year, s):
        return False
    m = _names(day.month)
    return bool(re.search(r"(?<!\d)0?%d(?:er)?\.?\s+%s" % (day.day, m), s) or re.search(r"%s\w*\s+%d(?!\d)" % (m, day.day), s))


def date_sentence(f, day, paper=None):
    if not isinstance(day, dt.date):
        return ""
    for text in (f["excerpt"], (paper["text"] if paper is not None else "")):
        for s in split_sentences(text):
            if prints_date(s, day):
                return s[:420]
    return ""


def dates_text(f, sentence):
    """For a comment day or a hearing that the quoted sentence doesn't print: the sentence that does, or an honest line."""
    out = []
    for key, what in (("deadline", "The day for comments"), ("hearing", "The day of the hearing")):
        day = f[key]
        if not isinstance(day, dt.date) or prints_date(sentence, day):
            continue
        line = date_sentence(f, day)
        out.append("%s: %s" % (what, line) if line else "%s isn't printed in this passage. Check it in the paper." % what)
    return "\n".join(out)


def source_of(f, paper):
    """The evidence for one finding, for every place that shows its summary."""
    sentence = f["hit"] or f["excerpt"] or ""
    page, pages = int(f["page"] or 0), int((paper["pages"] if paper is not None else 0) or 0)
    return {"sentence": sentence, "lang": (paper["lang"] if paper is not None else "") or "",
            "page": page, "page_text": ("p. %d of %d" % (page, pages) if pages >= page else "p. %d" % page) if page else "",
            "paper_id": paper.get_id() if paper is not None else "", "paper": (paper["title"] if paper is not None else "") or "",
            "body": (paper["body"] if paper is not None else "") or "",
            "published": C.iso(paper["published"]) if paper is not None else C.iso(f["published"]),
            "url": (paper["source_url"] if paper is not None else "") or "", "dates_text": dates_text(f, sentence)}


def file_numbers(f):
    text = " ".join([f["title"] or "", f["hit"] or "", f["excerpt"] or ""]
                    + [str(x[1]) for x in (f["facts"] or []) if isinstance(x, (list, tuple)) and len(x) == 2])
    out = []
    for rx in NUMBERS:
        for m in rx.finditer(text):
            if m.group(0) not in out:
                out.append(m.group(0))
    return out


def number_sentence(f, number):
    """Where this file prints its number: a sentence of the quoted passage, or the exhibit that carries it."""
    for s in split_sentences(f["excerpt"]):
        if number in s:
            return s[:420]
    for x in f["facts"] or []:
        if isinstance(x, (list, tuple)) and len(x) == 2 and number in str(x[1]):
            return "%s: %s" % (x[0], x[1])
    return f["title"] if number in (f["title"] or "") else ""


def address_key(f):
    """Street and civic number, folded. A stretch of street ("between A and B") has no key: too vague to compare."""
    s = re.sub(r"[,.]", " ", G.fold(f["address"]))
    if not s or re.search(r"\b(between|entre|posma|no .+ lidz)\b", s):
        return ""
    num = re.search(r"\b\d{1,5}[a-z]?\b(?!e\b)", s)
    if not num:
        return ""
    street = s[:num.start()] + " " + s[num.end():]
    street = re.sub(r"\b(rue|avenue|av|boulevard|boul|bd|chemin|ch|place|street|st|road|iela|iela|gatve|bulvaris|laukums|prospekts)\b", " ", street)
    street = re.sub(r"\(.*?\)", " ", street)
    words = [w for w in re.split(r"\s+", street) if w and w not in ("de", "du", "des", "la", "le", "l", "the")]
    return "%s %s" % (num.group(0), " ".join(words)) if words else ""


_MONTH = r"(jan\w*|fev\w*|feb\w*|mar\w*|avr\w*|apr\w*|mai\w*|juin\w*|jun\w*|juil\w*|jul\w*|aou\w*|aug\w*|sep\w*|oct\w*|okt\w*|nov\w*|dec\w*)"
_FR_RANGE = re.compile(r"\bdu (\d{1,2})(?:er)?(?: " + _MONTH + r")?(?: (20\d\d))? au (\d{1,2})(?:er)? " + _MONTH + r" (20\d\d)")
_LV_RANGE = re.compile(r"\bno (20\d\d)\. gada (\d{1,2})\. " + _MONTH + r" lidz (?:(20\d\d)\. gada )?(\d{1,2})\. " + _MONTH)
_TALK = re.compile(r"consult|comment|observ|registre|apsprie|viedok|priekslik|iebild|inscri|seance")
WORK_TOPICS = ("roadworks", "noise", "terraces", "trees", "transit", "heritage", "permits")


def _month(word):
    for names in (FR, LV, EN):
        for i, n in enumerate(names):
            if word.startswith(n[:4]) or (len(word) >= 3 and n.startswith(word)):
                return i + 1
    return 0


def _day(y, m, d):
    try:
        return dt.date(int(y), int(m), int(d))
    except ValueError:
        return None


def work_dates(f):
    """First and last day of works, an event or a season, read from the quoted passage. None when they aren't both printed."""
    if f["topic"] not in WORK_TOPICS:
        return None, None, ""
    for s in split_sentences(f["excerpt"]):
        t = G.fold(s)
        m = _FR_RANGE.search(t)
        if m and not _TALK.search(t[max(0, m.start() - 60):m.start()]):
            d1, m1, y1, d2, m2, y2 = m.groups()
            end_m = _month(m2)
            start_m = _month(m1) if m1 else end_m
            a, b = _day(y1 or (int(y2) - 1 if start_m > end_m else y2), start_m, d1), _day(y2, end_m, d2)
        else:
            m = _LV_RANGE.search(t)
            if not m or _TALK.search(t[max(0, m.start() - 60):m.start()]):
                continue
            y1, d1, m1, y2, d2, m2 = m.groups()
            a, b = _day(y1, _month(m1), d1), _day(y2 or y1, _month(m2), d2)
        if a and b and a <= b:
            return a, b, s[:420]
    return None, None, ""


def record_updated(city="", papers=None):
    """When a REAL paper last entered the record, and the newest one's own date. None, None before the first real paper."""
    from anvil.tables import app_tables
    entered = newest = None
    for p in (papers if papers is not None else app_tables.papers.search(is_demo=False)):
        if city and p["city"] != city:
            continue
        if p["created"] is not None and (entered is None or p["created"] > entered):
            entered = p["created"]
        if p["published"] is not None and (newest is None or p["published"] > newest):
            newest = p["published"]
    return (entered.date() if entered is not None else None), newest


def entered_day(f):
    """The day a finding reached the record. Papers can be entered days after their own date, so the weekly pages go by
    this day and nothing slips between two weeks. The demo is loaded in one go, so its papers' own dates are used."""
    if f["is_demo"] or f["created"] is None:
        return f["published"]
    return f["created"].date()
