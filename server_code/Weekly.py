"""Seven days at a time: a public page per borough, and a business view of one watch in four topics.

Both are made from the record when they are opened; nothing runs in the background. A finding belongs to the day it ENTERED the
record (Sources.entered_day), because papers appear days after their own date. Days are named by the last day of the seven.

Public page   #hood/<city>/<slug>/<last day>  and the same as plain HTML with a link preview at /week/<city>/<slug>[/<last day>].
              Only real findings; inside the app the fictional examples can be shown on request (#hood/.../examples).
Business view get_week: free = the last seven days of your first watch; every watch, earlier weeks and the CSV file are in the one-time unlock.
Weekly mail   Nobody gets mail until the owner has seen a preview, filled in a postal address and switched it on, and then presses
              Send for each week. Only people who said yes, with their words and the time kept; each mail carries its own stop link.
"""
import datetime as dt
import html
import re
import secrets

import anvil.email
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import CalendarFeed
from . import common as C
from . import DemoData
from . import Gazette as G
from . import Lifetime
from . import Sources as S

SECTIONS = [("terraces", "Terraces"), ("roadworks", "Roadworks"), ("liquor", "Liquor and late hours"), ("rivals", "Possible new competitors")]
RIVAL_WORDS = re.compile(r"\b(restaurant|cafe|bar|brasserie|bistro|brewpub|debit de boissons|cuisine|hotel|auberge|residence de tourisme|"
                         r"kafejnic\w*|restoran\w*|bars|krodzin\w*|viesnic\w*|naktsmitn\w*|short-term|tourist)\b")
RIVAL_TOPICS = ("permits", "zoning", "short_term")
CONSENT = "Yes, email me the weekly view of my watches once the weekly mail starts. I can stop it at any time."


def last_day(text):
    """The seven days end here: a date up to today, else today."""
    today = C.now().date()
    try:
        d = dt.date.fromisoformat(str(text)[:10])
    except ValueError:
        return today
    return min(d, today)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", G.fold(G.base_borough(name)).replace("–", "-")).strip("-")


def boroughs(city):
    out = {}
    for table in (app_tables.places, app_tables.findings):
        for r in table.search(city=city):
            name = G.base_borough(r["borough"])
            if name and slug(name):
                out.setdefault(slug(name), name)
    return dict(sorted(out.items(), key=lambda x: G.fold(x[1])))


def within(rows, end):
    start = end - dt.timedelta(days=6)
    out = [f for f in rows if S.entered_day(f) is not None and start <= S.entered_day(f) <= end]
    out.sort(key=lambda f: (f["deadline"] is None or f["deadline"] < C.now().date(), C.iso(f["deadline"]) or "", f["ref"]))
    return out


@anvil.server.callable
def list_hoods():
    """Every borough page, with how many real findings entered in the last seven days."""
    DemoData.ensure_loaded()
    today = C.now().date()
    cities = []
    for key, label in G.CITIES.items():
        week = within(app_tables.findings.search(city=key, is_demo=False), today)
        n = {}
        for f in week:
            n[slug(f["borough"])] = n.get(slug(f["borough"]), 0) + 1
        cities.append({"key": key, "label": label, "hoods": [{"slug": s, "name": name, "count": n.get(s, 0), "city": key}
                                                            for s, name in boroughs(key).items()]})
    return {"cities": cities}


def hood(city, name_slug, end, examples=False):
    names = boroughs(city) if city in G.CITIES else {}
    if name_slug not in names:
        return None
    from . import Record as R
    rows = [f for f in app_tables.findings.search(city=city, is_demo=bool(examples)) if slug(f["borough"]) == name_slug]
    end = last_day(end)
    entered, newest = S.record_updated(city)
    return {"city": city, "city_label": G.CITIES[city], "slug": name_slug, "name": names[name_slug], "start": C.iso(end - dt.timedelta(days=6)),
            "end": C.iso(end), "items": [R.finding_brief(f) for f in within(rows, end)], "prev": C.iso(end - dt.timedelta(days=7)),
            "next": C.iso(end + dt.timedelta(days=7)) if end + dt.timedelta(days=7) <= C.now().date() else "",
            "entered": C.iso(entered), "newest": C.iso(newest), "examples": bool(examples), "total": len(rows)}


@anvil.server.callable
def get_hood(city, name_slug, end="", examples=False):
    DemoData.ensure_loaded()
    d = hood(city, name_slug, end, examples)
    if d is None:
        return C.fail("There is no page for that borough.")
    from . import Street
    d["share"] = "%s/week/%s/%s/%s" % (Street.site(), city, name_slug, d["end"])
    d["has_examples"] = len(app_tables.findings.search(city=city, is_demo=True)) > 0
    return C.ok(**d)


# ---------------------------------------------------------------- the same page as plain HTML, with a link preview
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{about}"><link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="HappenTown"><meta property="og:title" content="{title}">
<meta property="og:description" content="{about}"><meta property="og:url" content="{url}"><meta property="og:image" content="{site}/_/theme/og-image.png">
<meta name="twitter:card" content="summary_large_image"><style>
:root{{color-scheme:light dark;--bg:#e9e5dd;--paper:#fbfaf6;--ink:#1d1915;--soft:#5c5349;--line:#d6cebf;--link:#1f4a3a;--mark:#f4dc86}}
@media(prefers-color-scheme:dark){{:root{{--bg:#14110e;--paper:#1e1915;--ink:#efe7d7;--soft:#b9ad99;--line:#3b3229;--link:#8fc7a6;--mark:#6b5a1c}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Figtree,system-ui,sans-serif}}
header{{background:#3b2618;border-bottom:4px solid #b8913f;color:#f4eddf;padding:14px 20px}}header a{{color:inherit;text-decoration:none;font:700 1.3rem Georgia,serif}}
main{{max-width:760px;margin:0 auto;padding:28px 20px 60px}}h1{{font:700 clamp(1.8rem,5vw,2.6rem)/1.1 Georgia,serif;margin:0 0 8px;text-wrap:balance}}
h2{{font:700 1.25rem/1.25 Georgia,serif;margin:0 0 4px}}h2 a{{color:inherit}}a{{color:var(--link)}}.s{{color:var(--soft);font-size:.92rem;margin:0}}
article{{border-top:1px solid var(--line);padding:20px 0}}article p{{margin:6px 0}}blockquote{{margin:10px 0;font:italic 1.02rem/1.6 Georgia,serif}}
mark{{background:var(--mark);color:inherit}}.b{{display:inline-block;background:#1f4a3a;color:#f7f3ea;padding:12px 18px;border-radius:6px;text-decoration:none;font-weight:600}}
nav{{display:flex;gap:18px;flex-wrap:wrap;margin:18px 0}}.box{{border-top:3px solid var(--ink);margin-top:26px;padding-top:18px}}@media print{{:root{{color-scheme:light}}.b,nav{{display:none}}}}
</style></head><body><header><a href="{site}/">HappenTown</a></header><main>{body}</main></body></html>"""


def _human(iso):
    from . import Follow
    return Follow.long_day(dt.date.fromisoformat(iso)) if iso else ""


def _updated_line(d):
    if not d["entered"]:
        return "No real paper from %s is in the record yet, so this page can't show any." % d["city_label"]
    return "The record for %s last took in a paper on %s." % (d["city_label"], _human(d["entered"]))


def _html(d, site):
    e = html.escape
    url = "%s/week/%s/%s/%s" % (site, d["city"], d["slug"], d["end"])
    n = len(d["items"])
    title = "%s: what entered the record, %s to %s" % (d["name"], _human(d["start"]), _human(d["end"]))
    about = ("%d council %s about %s, %s, each with its sentence and source." % (n, "finding" if n == 1 else "findings", d["name"], d["city_label"])) if n \
        else "No council paper about %s entered HappenTown's record in these seven days." % d["name"]
    out = ["<h1>%s, seven days of council papers</h1><p class='s'>%s to %s. %s</p>" % (e(d["name"]), _human(d["start"]), _human(d["end"]), e(_updated_line(d)))]
    if not n:
        out.append("<article><h2>Nothing in these seven days</h2><p>That only means no paper we read names a place in %s. "
                   "It doesn't mean the city decided nothing.</p></article>" % e(d["name"]))
    for x in d["items"]:
        s = x["source"]
        link = " <a href='%s' rel='noopener'>Official paper</a>" % e(s["url"], quote=True) if s["url"] else ""
        when = " · ".join(t for t in (x["deadline_text"], x["hearing_text"]) if t)
        out.append("<article><p class='s'>%s · %s · %s</p><h2><a href='%s/#case/%s'>%s</a></h2><p>%s</p>%s<blockquote lang='%s'><mark>%s</mark></blockquote>"
                   "<p class='s'>%s</p><p class='s'>%s, %s, %s.%s</p></article>" % (
                       e(x["topic_label"]), e(x["status_label"]), e(x["address"]), site, e(x["ref"], quote=True), e(x["title"]), e(x["summary"]),
                       "<p><b>%s</b></p>" % e(when) if when else "", e(s["lang"], quote=True), e(s["sentence"]), e(s["dates_text"]).replace("\n", "<br>"), e(s["body"]), e(s["page_text"]),
                       _human(s["published"]), link))
    nav = "<a href='%s/week/%s/%s/%s'>Seven days earlier</a>" % (site, d["city"], d["slug"], d["prev"])
    if d["next"]:
        nav += "<a href='%s/week/%s/%s/%s'>Seven days later</a>" % (site, d["city"], d["slug"], d["next"])
    out.append("<nav>%s</nav><div class='box'><h2>Is your address nearby?</h2><p>File a watch and see every paper that reaches it. Free.</p>"
               "<p><a class='b' href='%s/#watches/new'>Watch my address</a></p>"
               "<p class='s'>Summaries are written by a computer from the paper named beside them. Read the original before you act. Not legal advice.</p></div>" % (nav, site))
    return PAGE.format(title=e(title, quote=True), about=e(about, quote=True), url=e(url, quote=True), site=e(site, quote=True), body="".join(out))


def _serve(city, name_slug, end):
    from . import Street
    DemoData.ensure_loaded()
    d = hood(city, name_slug, end)
    if d is None:
        resp = anvil.server.HttpResponse(404, "There is no page for that borough. See %s/#hood" % Street.site())
        resp.headers["Content-Type"] = "text/plain; charset=utf-8"
        return resp
    resp = anvil.server.HttpResponse(200, _html(d, Street.site()))
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    resp.headers["Cache-Control"] = "public, max-age=900"
    return resp


@anvil.server.route("/week/:city/:name_slug")
def week_page(city="", name_slug="", **kw):
    return _serve(city, name_slug, "")


@anvil.server.route("/week/:city/:name_slug/:end")
def week_page_dated(city="", name_slug="", end="", **kw):
    return _serve(city, name_slug, end)


# ---------------------------------------------------------------- the business view
def section_of(f):
    if f["topic"] in ("terraces", "roadworks", "liquor"):
        return f["topic"]
    if f["topic"] in RIVAL_TOPICS and f["status"] != "refused" and RIVAL_WORDS.search(G.fold(" ".join([f["title"] or "", f["hit"] or "", f["excerpt"] or ""]))):
        return "rivals"
    return ""


def week_of(w, end):
    """One watch, seven days: findings inside its circle by section. City-wide papers without a place aren't in a circle."""
    from . import Record as R
    out = {k: [] for k, _ in SECTIONS}
    for f in within(app_tables.findings.search(city=w["city"]), end):
        k = section_of(f)
        d = G.distance_m(w["lat"], w["lng"], f["lat"], f["lng"])
        if k and d is not None and d <= float(w["radius"] or 300):
            b = R.finding_brief(f)
            b["distance_text"], b["section"] = G.distance_text(d), dict(SECTIONS)[k]
            out[k].append(b)
    return out


def my_watches(user):
    return [w for w in app_tables.watches.search(tables.order_by("created", ascending=True), user=user) if w["active"] is not False]


@anvil.server.callable(require_user=True)
def get_week(watch_id="", end=""):
    DemoData.ensure_loaded()
    me = C.require_user()
    ws = my_watches(me)
    row = app_tables.member_prefs.get(user=me)
    base = {"watches": [{"id": w.get_id(), "name": w["name"], "address": w["address"]} for w in ws], "unlocked": Lifetime.unlocked(me),
            "weekly": bool(row is not None and row["weekly"]), "consent": CONSENT, "mail_on": bool((C.get_setting("weekly_mail") or {}).get("on"))}
    if not ws:
        return C.ok(sections=[], watch=None, **base)
    w = next((x for x in ws if x.get_id() == watch_id), ws[0])
    today, end = C.now().date(), last_day(end)
    if (w != ws[0] or end != today) and not base["unlocked"]:
        return dict(C.fail("Other watches and earlier weeks are part of the one-time unlock."), locked=True)
    got = week_of(w, end)
    entered, _new = S.record_updated(w["city"])
    return C.ok(watch={"id": w.get_id(), "name": w["name"], "address": w["address"], "lat": w["lat"], "lng": w["lng"], "radius": w["radius"] or 300, "radius_text": G.distance_text(w["radius"] or 300),
                       "city_label": G.CITIES[w["city"]], "city": w["city"]},
                sections=[{"key": k, "label": label, "items": got[k]} for k, label in SECTIONS], start=C.iso(end - dt.timedelta(days=6)), end=C.iso(end),
                prev=C.iso(end - dt.timedelta(days=7)), next=C.iso(end + dt.timedelta(days=7)) if end + dt.timedelta(days=7) <= today else "",
                entered=C.iso(entered), **base)


CSV_HEAD = ["Place", "Address", "Distance", "Kind", "Title", "Summary", "Status", "Comments close", "Hearing", "File address", "Reference",
            "The paper says", "Paper", "Published by", "Paper date", "Page", "Official link", "Fictional example"]


def csv_line(cells):
    out = []
    for c in cells:
        s = "" if c is None else str(c)
        if s[:1] in "=+-@\t":  # a spreadsheet must read this as words, never as a formula
            s = "'" + s
        out.append('"%s"' % s.replace('"', '""'))
    return ",".join(out)


def csv_row(place, address, b):
    s = b["source"]
    return csv_line([place, address, b.get("distance_text", ""), b.get("section") or b["topic_label"], b["title"], b["summary"], b["status_label"],
                     b["deadline"], b["hearing"], b["address"], b["ref"], s["sentence"], s["paper"], s["body"], s["published"], s["page_text"], s["url"],
                     "yes" if b["demo"] else "no"])


@anvil.server.callable(require_user=True)
def week_csv(watch_id="", end=""):
    me = C.require_user()
    if not Lifetime.unlocked(me):
        return dict(C.fail("The spreadsheet file is part of the one-time unlock."), locked=True)
    ws = my_watches(me)
    w = next((x for x in ws if x.get_id() == watch_id), None)
    if w is None:
        return C.fail("That watch isn't yours.")
    end = last_day(end)
    got = week_of(w, end)
    rows = [csv_line(CSV_HEAD)] + [csv_row(w["name"], w["address"], b) for k, _ in SECTIONS for b in got[k]]
    return C.ok(csv="\ufeff" + "\r\n".join(rows) + "\r\n", count=len(rows) - 1, filename="happentown-week-%s.csv" % C.iso(end))


# ---------------------------------------------------------------- the weekly mail: consent first, off until the owner acts
@anvil.server.callable(require_user=True)
@tables.in_transaction
def set_weekly(flag):
    row = CalendarFeed.prefs(C.require_user())
    row.update(weekly=bool(flag), weekly_text=CONSENT if flag else "", weekly_at=C.now())
    if flag and not row["weekly_key"]:
        row["weekly_key"] = secrets.token_urlsafe(24)
    return C.ok(weekly=bool(flag))


def mail_for(user, row, end):
    """(subject, text) of one person's weekly mail. Fictional examples are never mailed."""
    from . import Street
    parts, n = [], 0
    for w in my_watches(user):
        got = week_of(w, end)
        lines = []
        for k, label in SECTIONS:
            for b in [x for x in got[k] if not x["demo"]]:
                n += 1
                s = b["source"]
                lines.append("- %s: %s (%s)\n  %s\n  The paper says: \"%s\"\n  %s%s, %s, %s %s\n  %s/#case/%s" % (
                    label, b["title"], b["distance_text"], " · ".join(t for t in (b["status_label"], b["deadline_text"], b["hearing_text"]) if t),
                    s["sentence"], s["dates_text"].replace("\n", "\n  ") + "\n  " if s["dates_text"] else "", s["body"], s["page_text"], s["published"], s["url"], Street.site(), b["ref"]))
        parts.append("%s, %s\n%s" % (w["name"], w["address"], "\n\n".join(lines) or "Nothing entered the record inside this circle."))
    conf = C.get_setting("weekly_mail") or {}
    text = ("Your seven days to %s\n\n%s\n\nSummaries are written by a computer. Read the official paper before you act. Not legal advice.\n\n"
            "You get this because you said: \"%s\"\nStop it with one press: %s/_/api/weekly/stop/%s\n%s\n" % (
                _human(C.iso(end)), "\n\n\n".join(parts) or "You have no active watch.", CONSENT, Street.site(), row["weekly_key"] or "", conf.get("postal", "")))
    return "HappenTown: %d %s near your places" % (n, "finding" if n == 1 else "findings"), text


def _mail_state():
    conf = C.get_setting("weekly_mail") or {}
    yes = [r for r in app_tables.member_prefs.search(weekly=True) if r["user"] is not None and r["user"]["enabled"] is not False]
    today = C.iso(C.now().date())
    done = [r for r in yes if (r["weekly_sent"] or "") > C.iso(C.now().date() - dt.timedelta(days=6))]
    return {"on": bool(conf.get("on")), "postal": conf.get("postal", ""), "previewed": conf.get("previewed") or "", "people": len(yes),
            "waiting": len(yes) - len(done), "today": today}


@anvil.server.callable(require_user=True)
def weekly_mail_state():
    C.require_admin()
    return _mail_state()


@anvil.server.callable(require_user=True)
def weekly_mail_preview():
    """The mail as the admin would get it for their own watches. Shown on the page, not sent."""
    me = C.require_admin()
    row = app_tables.member_prefs.get(user=me)
    subject, text = mail_for(me, row if row is not None else {"weekly_key": "your-own-key"}, C.now().date())
    conf = dict(C.get_setting("weekly_mail") or {})
    conf["previewed"] = C.iso(C.now())
    C.set_setting("weekly_mail", conf)
    return C.ok(subject=subject, text=text, state=_mail_state())


@anvil.server.callable(require_user=True)
def weekly_mail_switch(on, postal=""):
    C.require_admin()
    conf = dict(C.get_setting("weekly_mail") or {})
    if on:
        if not conf.get("previewed"):
            return C.fail("Look at the preview first.")
        postal = C.text(postal, 300)
        if len(postal) < 10:
            return C.fail("Mail like this must name who sends it: fill in a business name and postal address.")
        conf["postal"] = postal
    conf["on"] = bool(on)
    C.set_setting("weekly_mail", conf)
    return C.ok(state=_mail_state())


@anvil.server.callable(require_user=True)
def weekly_mail_send():
    """One press, one week: up to 40 people who haven't had this week's mail. Refused while the switch is off."""
    C.require_admin()
    if not _mail_state()["on"]:
        return C.fail("The weekly mail is switched off.")
    today = C.now().date()
    sent = failed = 0
    for r in app_tables.member_prefs.search(weekly=True):
        u = r["user"]
        if u is None or u["enabled"] is False or not u["email"] or (r["weekly_sent"] or "") > C.iso(today - dt.timedelta(days=6)):
            continue
        if not my_watches(u):  # nothing to tell somebody without a watch
            continue
        if sent + failed >= 40:
            break
        subject, text = mail_for(u, r, today)
        try:
            anvil.email.send(to=u["email"], from_name="HappenTown", subject=subject, text=text)
        except Exception as e:  # one bad address must not stop the others; the count is shown to the admin
            print("weekly mail failed: %s" % type(e).__name__)
            failed += 1
            continue
        r["weekly_sent"] = C.iso(today)
        sent += 1
    return C.ok(sent=sent, failed=failed, state=_mail_state())


@anvil.server.http_endpoint("/weekly/stop/:key", methods=["GET", "POST"])
def weekly_stop(key="", **kw):
    row = app_tables.member_prefs.get(weekly_key=key) if isinstance(key, str) and len(key) > 20 else None
    if row is not None:
        row.update(weekly=False, weekly_text="", weekly_at=C.now())
    return anvil.server.HttpResponse(200, "The weekly mail is stopped. Your watches stay as they are." if row is not None
                                     else "This stop link isn't valid any more. You can switch the weekly mail off at HappenTown, on the weekly view.")
