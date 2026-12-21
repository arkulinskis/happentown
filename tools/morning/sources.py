"""Where the papers come from. Each source has list(store, since) -> paper dicts, and text(paper) -> the text to read.

  avis     Montréal public notices, all boroughs (one official page, a PDF each)
  council  Montréal agendas and minutes: the sittings page gives borough + date + hour, the PDFs' names follow from it
  gazette  Riga city council rules and decisions in Latvijas Vēstnesis, the official gazette
  cases    Riga construction cases opened each day (BIS open data, CC0)

Text comes back with [p3] page marks. A paper dict: key, source, city, kind, body, borough, title, published, lang, url,
plus "context" (facts the reader may use although they aren't in the text) and "skip" (why it must not be read).
"""
import datetime as dt
import json
import re
from collections import defaultdict

import pymupdf
from bs4 import BeautifulSoup

from .base import StepError, fetch, fold, pdf_exists, squeeze

FR_MONTHS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre", "decembre"]
# Never collected: notices about private people's belongings, debts and evictions.
PRIVATE = re.compile(r"evict|expuls|biens? (?:meuble|mobilier|abandonn|non reclam)|effets (?:mobilier|personnel)|vente (?:a l.encan|pour (?:defaut|taxes|non))|defaut de paiement|succession")
ROUTINE = re.compile(r"calendrier des seances|appel d.offres|offre d.emploi|etats? financiers?|rapport financier")


def soup(data):
    return BeautifulSoup(data, "html.parser")


def fr_date(s):
    m = re.search(r"(\d{1,2})(?:er)?\s+(%s)\s+(20\d\d)" % "|".join(FR_MONTHS), fold(s))
    return dt.date(int(m.group(3)), FR_MONTHS.index(m.group(2)) + 1, int(m.group(1))) if m else None


def pdf_text(data, stop=None, max_pages=60):
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        raise StepError("the PDF can't be opened")
    out = []
    for i, page in enumerate(doc):
        t = page.get_text()
        if i >= max_pages or (stop and i and stop.search(t)):
            break
        out.append("[p%d]\n%s" % (i + 1, t))
    text = "\n".join(out)
    if len(squeeze(re.sub(r"\[p\d+\]", "", text))) < 80:
        raise StepError("the PDF is a scan without text")
    return text, len(doc)


# ------------------------------------------------------------------ Montréal public notices
class Avis:
    id, name = "avis", "Montréal public notices"
    URL = "https://ville.montreal.qc.ca/portal/page?_pageid=5798,43301618&_dad=portal&_schema=PORTAL"

    @classmethod
    def parse(cls, html):
        out, day = [], None
        for el in soup(html).select("#print h2, #print li.pdf"):
            if el.name == "h2":
                day = fr_date(el.get_text())
                continue
            a, strong = el.find("a", href=True), el.find("strong")
            m = re.search(r"pdfav(\d+)\.pdf", a["href"]) if a else None
            if not (m and day):
                continue
            title, where = squeeze(a.get_text().replace("_", " ")), squeeze(strong.get_text()) if strong else ""
            f = fold(title)
            skip = "about a private person" if PRIVATE.search(f) else "routine" if ROUTINE.search(f) else ""
            out.append({"key": "mtl-avis:" + m.group(1), "source": cls.id, "city": "mtl", "kind": "notice",
                        "body": where or "Ville de Montréal", "borough": where if "Ville de" not in where else "",
                        "title": title, "published": day.isoformat(), "lang": "fr", "url": a["href"], "skip": skip})
        return out

    @classmethod
    def list(cls, store, since):
        found = cls.parse(fetch(cls.URL).decode("latin-1"))
        if not found:
            raise StepError("the notices page has changed: no notices found on it")
        return [p for p in found if p["published"] >= since]

    @staticmethod
    def text(p):
        return pdf_text(fetch(p["url"]))


# ------------------------------------------------------------------ Montréal councils
class Council:
    id, name = "council", "Montréal council agendas and minutes"
    URL = "https://montreal.ca/seances-des-conseils"
    FILES = "https://ville.montreal.qc.ca/documents/Adi_Public/"
    CODES = {"ahuntsic": "Ahu", "anjou": "Anj", "cote-des-neiges": "Cdn", "lile-bizard": "Ibs", "lachine": "Lac",
             "lasalle": "Las", "plateau": "Pmr", "sud-ouest": "Sud", "mercier": "Mhm", "montreal-nord": "Mtn",
             "outremont": "Out", "pierrefonds": "Pir", "riviere-des-prairies": "Rdp", "rosemont": "Rpp",
             "saint-laurent": "Slt", "saint-leonard": "Sle", "verdun": "Ver", "ville-marie": "Vma", "villeray": "Vsm"}
    AGENDAS = ("ODJ_LP", "ODJ", "ODJ_LPP", "ODJP")  # short list first; the others append hundreds of pages of files
    DOSSIER = re.compile(r"Dossier\s*#|Sommaire décisionnel|Système de gestion des décisions", re.I)

    @classmethod
    def parse(cls, html):
        page = soup(html)
        m = re.search(r"\b(%s) (20\d\d)\b" % "|".join(FR_MONTHS), fold(page.get_text(" ")))
        if not m:
            return []
        year, month = int(m.group(2)), FR_MONTHS.index(m.group(1)) + 1
        out = []
        for li in page.select("li.hub-calendar__day"):
            head = li.select_one(".hub-calendar__day-header")
            day = re.search(r"\d+", head.get_text()) if head else None
            for a in li.select('a[href*="/conseils-decisionnels/"]') if day else []:
                kind, title = a.select_one(".list-group-surtitle"), a.select_one("h3")
                hour = re.search(r"(\d{1,2}) h (\d\d)", fold(a.get_text(" ")))
                slug = a["href"].rsplit("/", 1)[-1]
                code = "CM" if slug == "conseil-municipal" else next(("CA_" + c for k, c in cls.CODES.items() if k in slug), None)
                if not (kind and title and hour and code) or "extra" in fold(kind.get_text()):
                    continue
                name = squeeze(title.get_text())
                out.append({"code": code, "day": dt.date(year, month, int(day.group())).isoformat(),
                            "hour": "%02dh%s" % (int(hour.group(1)), hour.group(2)), "body": name,
                            "borough": "" if code == "CM" else re.sub(r"^Conseil d.arrondissement (?:de |du |d.)", "", name)})
        return out

    @classmethod
    def list(cls, store, since):
        sittings = cls.parse(fetch(cls.URL).decode("utf-8", "replace"))
        if not sittings:
            raise StepError("the sittings page has changed: no sittings found on it")
        for s in sittings:
            store.remember_sitting("%s %s" % (s["code"], s["day"]), s["day"], s)
        out, today = [], dt.date.today().isoformat()
        oldest = (dt.date.today() - dt.timedelta(days=75)).isoformat()  # minutes appear after the next sitting
        for s in store.sittings(oldest):
            borough = {"Plateau-Mont-Royal": "Le Plateau-Mont-Royal", "Sud-Ouest": "Le Sud-Ouest"}.get(s["borough"], s["borough"])
            for what, types in (("agenda", cls.AGENDAS), ("minutes", ("PV",))):
                key = "mtl-%s:%s:%s" % (what, s["code"], s["day"])
                if store.get(key) or (what == "agenda" and s["day"] < since) or (what == "minutes" and s["day"] >= today):
                    continue
                for t in types:
                    url = "%s%s/%s_%s_ORDI_%s_%s_FR.pdf" % (cls.FILES, s["code"], s["code"], t, s["day"], s["hour"])
                    if pdf_exists(url):
                        word = "Ordre du jour" if what == "agenda" else "Procès-verbal"
                        out.append({"key": key, "source": cls.id, "city": "mtl", "kind": what, "body": s["body"],
                                    "borough": borough, "title": "%s, séance ordinaire du %s" % (word, s["day"]),
                                    "published": min(s["day"], today), "lang": "fr", "url": url, "sitting": s["day"],
                                    "context": "The council sits on %s at %s." % (s["day"], s["hour"].replace("h", ":"))
                                    if what == "agenda" else "These are the minutes of the sitting of %s: decisions are final." % s["day"]})
                        break
        return out

    @classmethod
    def text(cls, p):
        return pdf_text(fetch(p["url"], max_mb=220), stop=cls.DOSSIER, max_pages=60)


# ------------------------------------------------------------------ Riga: the official gazette
class Gazette:
    id, name = "gazette", "Riga rules and decisions (Latvijas Vēstnesis)"
    URL = "https://www.vestnesis.lv/"
    RIGA = re.compile(r"\brigas (?:domes?|valstspilsetas|pilsetas)\b")

    @classmethod
    def parse(cls, html):
        page = soup(html)
        prev = page.find("a", id="left", href=re.compile(r"/laidiens/"))
        prev = prev["href"] if prev else None
        d = page.select_one(".laidiensNav .date")
        m = re.search(r"(\d{1,2})\.(\d{1,2})\.(20\d\d)", d.get_text()) if d else None
        day = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
        out = []
        for a in page.select("a.innerItem[href]"):
            num = re.search(r"/op/(20\d\d/\d+\.\d+)$", a["href"])  # numbers like 245.IZ6 are notices about people's debts
            title, sub = a.select_one(".title"), a.select_one(".subTitle")
            if not (num and title and day):
                continue
            title, sub = squeeze(title.get_text()), squeeze(sub.get_text()) if sub else ""
            if cls.RIGA.search(fold(title + " " + sub)):
                out.append({"key": "rix-op:" + num.group(1), "source": cls.id, "city": "rix",
                            "kind": "bylaw" if "noteikumi" in fold(sub + title) else "notice", "body": "Rīgas dome", "borough": "",
                            "title": title, "published": day.isoformat(), "lang": "lv", "url": a["href"]})
        return day, prev, out

    @classmethod
    def list(cls, store, since):
        out, url, seen_any = [], cls.URL, False
        for _ in range(35):
            day, prev, items = cls.parse(fetch(url).decode("utf-8", "replace"))
            seen_any = seen_any or day is not None
            if day is None or day.isoformat() < since:
                break
            out += items
            if not prev:
                break
            url = prev
        if not seen_any:
            raise StepError("the gazette's page has changed: no issue found on it")
        return out

    @staticmethod
    def text(p):
        body = soup(fetch(p["url"])).select_one(".docContent")
        if body is None:
            raise StepError("the gazette's page has changed: no document text")
        return "[p1]\n" + body.get_text("\n", strip=True), 1


# ------------------------------------------------------------------ Riga: construction cases
class Cases:
    id, name = "cases", "Riga construction cases"
    API = "https://data.gov.lv/dati/api/3/action/datastore_search"
    TABLE = "4f5648b2-fed8-4722-987f-9a36dfa331dc"
    OFFICE = "RĪGAS VALSTSPILSĒTAS PAŠVALDĪBAS PILSĒTAS ATTĪSTĪBAS DEPARTAMENTS"
    BIG = ("jauna buvnieciba", "nojauksana", "parbuve", "restauracija")
    INSIDE = re.compile(r"dzivok|telpu grup|\bistab|\d+[a-z]?\s?-\s?\d+\s*(?:,|\)|$)")  # work inside one flat

    @classmethod
    def group(cls, records, since, today):
        days = defaultdict(list)
        for r in records:
            day, name = (r["Lietas_izveidosanas_datums"] or "")[:10], squeeze(r["Objekta_nosaukums"])
            kind = fold(r["Buvniecibas_veids"])
            if since <= day < today and any(kind.startswith(b) for b in cls.BIG) and not cls.INSIDE.search(fold(name)):
                days[day].append("%d. %s. Būvniecības veids: %s. Dokuments: %s. Stadija: %s. Lietas numurs: %s." % (
                    len(days[day]) + 1, name.rstrip("."), r["Buvniecibas_veids"], r["Buvniecibas_iesnieguma_veids"],
                    r["Aktuala_stadija"], r["Buvniecibas_lietas_numurs"]))
        return [{"key": "rix-bis:" + d, "source": cls.id, "city": "rix", "kind": "register", "borough": "",
                 "body": "Rīgas Pilsētas attīstības departaments", "title": "Būvniecības lietas, kas atvērtas %s" % d,
                 "published": d, "lang": "lv", "url": "https://data.gov.lv/dati/lv/dataset/bis_jlyakg7hgslonjnwyrwc6w",
                 "text": "[p1]\n" + "\n".join(lines),
                 "context": "Construction cases opened on %s. Stage 'Iecere' = an intention was filed; 'Būvdarbi' = works may start." % d}
                for d, lines in sorted(days.items())]

    @classmethod
    def list(cls, store, since):
        rows = []
        for page in range(8):
            r = json.loads(fetch(cls.API, params={"resource_id": cls.TABLE, "limit": 300, "offset": 300 * page,
                                                  "sort": "Lietas_izveidosanas_datums desc",
                                                  "filters": json.dumps({"Atbildigas_iestades_nosaukums": cls.OFFICE})}))
            got = r["result"]["records"]
            rows += got
            if not got or (got[-1]["Lietas_izveidosanas_datums"] or "")[:10] < since:
                break
        if not rows:
            raise StepError("the construction register returned nothing")
        return cls.group(rows, since, dt.date.today().isoformat())

    @staticmethod
    def text(p):
        return p["text"], 1


ALL = [Avis, Council, Gazette, Cases]
BY_ID = {s.id: s for s in ALL}
