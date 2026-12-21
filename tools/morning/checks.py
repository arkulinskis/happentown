"""Compares what Claude wrote with the paper, by plain code. Each item is published, held for you, or dropped.

  dropped  it is about a private person
  held     the quote isn't in the paper, a number or a date isn't in it, or Claude said it was unsure
"""
import datetime as dt
import re

from .base import fold, squeeze
from .reader import STATUSES, TOPICS

MONTHS = [("janv", "jan"), ("fevr", "febr"), ("mars", "mart"), ("avril", "apr"), ("mai", "maij"), ("juin", "jun"), ("juil", "jul"),
          ("aout", "aug"), ("sept",), ("octo", "okto"), ("nove",), ("dece",)]
QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "–": "-", "—": "-", "‑": "-", "\u00ad": None,
                        "ﬁ": "fi", "ﬂ": "fl", "\u00a0": " ", "\u202f": " ", "…": "..."})


def plain(s):
    return re.sub(r"\s+", " ", (s or "").translate(QUOTES)).strip()


def tight(s):
    """For comparing quotes: PDF line breaks add and lose spaces, so none are compared."""
    return re.sub(r"\s+", "", plain(re.sub(r"\[p\d+\]\n", "", s))).lower()


def page_of(text, quote):
    want = tight(quote)[:60]
    parts = re.split(r"\[p(\d+)\]\n", text)
    for num, body in zip(parts[1::2], parts[2::2]):
        if want and want in tight(body):
            return int(num)
    return 1


def numbers(s, parts=False):
    """Numbers of 3 digits or more, written any way ('10 000 $', '10,000', '621 504,23'), as bare digits.
    parts=True (for the paper) also counts the pieces, since a PDF can run two numbers together. '$1.05M' -> '105*'."""
    s = re.sub(r"\b\d{1,2}[:h.]\d\d\s?(?:[ap]\.?m\b\.?)?", " ", plain(s), flags=re.I) if ":" in s else plain(s)
    out = set()
    for m in re.finditer(r"\b(\d+)[.,](\d+)\s?(?:M\b|million|billion|milj)", s):
        out.add((m.group(1) + m.group(2)).rstrip("0") + "*")
    s = re.sub(r"\b\d+[.,]\d+\s?(?:M\b|million|billion|milj)", " ", s) if not parts else s
    for m in re.finditer(r"\d+(?:[ .,]\d{3})+(?:[.,]\d{1,2})?(?!\d)|\d+[.,]\d+|\d+", s):
        out.add(re.sub(r"\D", "", m.group()))
        if parts:
            out.update(re.findall(r"\d+", m.group()))
    return {n for n in out if len(n) >= 3 or n.endswith("*")}


def date_printed(day, text):
    """Is this calendar day in the text ('11 janvier 2027', '2027. gada 11. janvari', '11.01.2027', '2027-01-11')?"""
    f = plain(fold(text))
    d, m = day.day, day.month
    if day.isoformat() in f or re.search(r"\b0?%d\s?[./]\s?0?%d\s?[./]\s?%d\b" % (d, m, day.year), f):
        return True
    names = "|".join(MONTHS[m - 1])
    return bool(re.search(r"\b0?%d(?:er)?\.?\s+(?:%s)" % (d, names), f)) and str(day.year) in f


def _day(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def check(paper, text, raw):
    """(item ready for the site, [doubts]) or (None, why it was dropped)."""
    if raw["names_private_person"]:
        return None, ["about a private person"]
    doubts = []
    d = {k: squeeze(raw[k]) for k in ("title", "summary", "action", "address", "excerpt", "hit", "contact")}
    d["topic"], d["status"] = raw["topic"], raw["status"]
    if d["topic"] not in TOPICS or d["status"] not in STATUSES or len(d["title"]) < 5:
        return None, ["incomplete"]
    d["facts"] = [[squeeze(f["label"])[:40], squeeze(f["value"])[:120]] for f in raw["facts"] if f["label"] and f["value"]][:5]
    whole = tight(text)
    if len(tight(d["excerpt"])) < 15 or tight(d["excerpt"]) not in whole:
        doubts.append("the quoted passage isn't in the paper word for word")
    if not d["hit"] or d["hit"] not in d["excerpt"]:
        d["hit"] = d["excerpt"][:200]
    allowed = numbers(text + " " + paper["title"] + " " + paper.get("context", "") + " " + paper["published"][:4], parts=True)
    said = numbers(" . ".join([d["title"], d["summary"], d["action"], d["address"]] + [v for _, v in d["facts"]]))
    strange = sorted(n for n in said - allowed if not ((len(n) >= 4 or n.endswith("*")) and any(a.startswith(n.rstrip("*")) for a in allowed)))
    if strange:
        doubts.append("numbers that aren't in the paper: " + ", ".join(strange[:5]))
    for field, label in (("deadline", "deadline"), ("hearing", "hearing")):
        day = _day(raw[field])
        if day and day.isoformat() < paper["published"] or (day and field == "hearing" and d["status"] in ("adopted", "granted", "refused")):
            day = None  # the past sitting that decided it isn't something to attend
        d[field] = day.isoformat() if day else ""
        if day and not date_printed(day, text + "\n" + paper.get("context", "") + "\n" + paper["title"]):
            doubts.append("the %s (%s) isn't printed in the paper" % (label, d[field]))
            d[field] = ""
    if raw["unsure"].strip():
        doubts.append("Claude was unsure: " + squeeze(raw["unsure"])[:160])
    d["page"] = page_of(text, d["excerpt"])
    d["borough"] = paper.get("borough", "")
    return d, doubts
