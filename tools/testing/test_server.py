"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "Bob", "a name comes from the email when none is set"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- the record (public)
D = M["demo_content"]
as_user(None)
meta = call("get_meta")
assert {c["key"] for c in meta["cities"]} == {"mtl", "rix"} and len(meta["topics"]) == 12 and meta["roles"]
stats = call("get_stats")
assert M["DemoData"].state() == "loaded", "the demo loads on the first visit"
assert stats["papers"] == len(D.PAPERS) and stats["findings"] == len(D.FINDINGS) and stats["pages"] > 1000
assert stats["real_pages"] == 0, "fictional example papers are never counted as read"
assert len(T.places.search()) == len(D.PLACES)
rec = call("get_record", "mtl", "", "", "findings", 200)
assert rec["total"] == len([f for f in D.FINDINGS if f["paper"].startswith("mtl")]) and rec["findings"]
assert call("get_record", "", "saint-denis", "terraces")["total"] >= 1, "words + topic filter"
assert call("get_record", "", "zzzz-nothing")["total"] == 0
assert call("get_record", "nowhere", "", "nonsense", "findings", "x")["findings"], "bad city/topic/limit fall back"
pap = call("get_record", "rix", "", "", "papers")
assert pap["papers"] and all(p["city"] == "rix" for p in pap["papers"])
assert all("fictional" in p["title_en"] for p in pap["papers"]), "demo papers say they are fictional"
terrace = call("get_record", "mtl", "4517", "terraces")["findings"][0]
case = ok(call("get_case", terrace["id"]))
assert case["case"]["ex_hit"] and case["case"]["ex_hit"] in case["case"]["excerpt"] and case["mine"] is None
assert case["case"]["paper"]["id"] and isinstance(case["near"], list)
bad(call("get_case", "nope"))
paper = ok(call("get_paper", case["case"]["paper"]["id"]))
assert paper["findings"] and paper["paper"]["text_preview"]
bad(call("get_paper", "nope"))
mp = call("get_map", "rix")
assert mp["pins"] and not mp["watches"] and mp["signed_in"] is False
assert call("get_map", "elsewhere")["city"] == "mtl"
hz = call("get_hearings", "", False, 120)
assert hz["events"] and all(e["days"] >= 0 for e in hz["events"])
assert hz["events"] == sorted(hz["events"], key=lambda e: (e["date"], e["kind"]))
ics = ok(call("case_ics", terrace["id"]))
assert ics["ics"].startswith("BEGIN:VCALENDAR") and "DTSTART;VALUE=DATE:" in ics["ics"]
no_dates = next(f for f in T.findings.search() if f["deadline"] is None and f["hearing"] is None)
bad(call("case_ics", no_dates.get_id()))
for lang in ("en", "fr", "lv"):
    letter = ok(call("draft_letter", terrace["id"], lang, "support"))
    assert terrace["ref"] in letter["text"] and letter["lang"] == lang
assert "Je m'oppose" in ok(call("draft_letter", terrace["id"], "fr", "object"))["text"]
assert ok(call("draft_letter", terrace["id"], "xx", "xx"))["lang"] == "en"
bad(call("draft_letter", "nope"))

# ---------------------------------------------------------------------------------- watches + the docket
for fn, args in [("get_docket", ()), ("list_watches", ()), ("save_watch", ({},)), ("locate", ("mtl", "Saint-Denis")),
                 ("add_sample_watch", ("x",)), ("set_saved", ("x",)), ("mark_all_read", ())]:
    assert denied(fn, *args), fn
as_user(ana)
d0 = call("get_docket")
assert d0["items"] == [] and d0["watches"] == 0
lw = call("list_watches")
assert lw["watches"] == [] and len(lw["samples"]) == len(D.SAMPLE_WATCHES) and lw["free_max"] == 12
bad(call("locate", "paris", "Rue de Rivoli"))
bad(call("locate", "mtl", "x"))
bad(call("locate", "mtl", "Some Street That Does Not Exist"))
place = ok(call("locate", "mtl", "4520 rue saint-denis"))["place"]
assert place["name"] == "Rue Saint-Denis" and place["borough"]
bad(call("save_watch", {"city": "mtl", "address": "4520 Rue Saint-Denis", "topics": []}), "needs a topic")
bad(call("save_watch", {"city": "mtl", "address": "", "topics": ["terraces"]}))
bad(call("save_watch", {"city": "mtl", "address": "Somewhere", "lat": 56.95, "lng": 24.1, "topics": ["terraces"]}), "point outside the city")
w = ok(call("save_watch", {"city": "mtl", "name": "Bistro", "address": "4520 Rue Saint-Denis", "lat": place["lat"], "lng": place["lng"],
                            "borough": place["borough"], "radius": 290, "role": "restaurant", "topics": ["terraces", "nonsense", "liquor"]}))
assert w["watch"]["radius"] == 300 and w["watch"]["topics"] == ["terraces", "liquor"] and w["found"] > 0
assert w["watch"]["partner"] == "PlanPlate"
dk = call("get_docket")
assert dk["items"] and dk["counts"]["all"] == len(dk["items"]) and dk["counts"]["unread"] == dk["counts"]["all"]
lv = {i["level"] for i in dk["items"]}
assert "affects" in lv, "a terrace next door affects a restaurant"
top = next(i for i in dk["items"] if i["ref"] == terrace["ref"])
assert top["level"] == "affects" and top["distance_text"] and top["watch_name"] == "Bistro"
assert call("get_docket", "nonsense")["which"] == "all"
assert all(i["level"] == "affects" for i in call("get_docket", "affects")["items"])
c2 = ok(call("get_case", terrace["id"]))
assert c2["mine"]["level"] == "affects" and c2["mine"]["reasons"] and c2["mine"]["watch_name"] == "Bistro"
assert call("get_docket")["counts"]["unread"] == dk["counts"]["unread"] - 1, "opening a case marks it read"
ok(call("set_saved", top["notice_id"], True))
ok(call("set_note", top["notice_id"], "Ask about the 1.8 m"))
assert [i["ref"] for i in call("get_docket", "saved")["items"]] == [terrace["ref"]]
assert ok(call("get_case", terrace["id"]))["mine"]["note"] == "Ask about the 1.8 m"
assert "4520 Rue Saint-Denis" in ok(call("draft_letter", terrace["id"], "en"))["text"], "the letter names your address"
mp = call("get_map", "mtl")
assert mp["watches"] and any(p["level"] == "affects" for p in mp["pins"])
assert call("get_hearings", "", True)["events"], "my watches' hearings"
assert ok(call("mark_all_read"))["count"] >= 1 and call("get_docket")["counts"]["unread"] == 0
# someone else
as_user(bob)
bad(call("set_saved", top["notice_id"], True), "not your notice")
bad(call("set_note", top["notice_id"], "x"))
bad(call("set_read", top["notice_id"]))
bad(call("save_watch", {"city": "mtl", "address": "Rue Rachel Est", "topics": ["housing"]}, w["watch"]["id"]), "not your watch")
bad(call("set_watch_active", w["watch"]["id"], False))
bad(call("delete_watch", w["watch"]["id"]))
assert call("get_case", terrace["id"])["mine"]["notice_id"] is None
# samples, pause, edit, delete
s1 = D.SAMPLE_WATCHES[0]["key"]
r1 = ok(call("add_sample_watch", s1))
assert r1["found"] > 0
assert ok(call("add_sample_watch", s1)).get("existed"), "adding the same example twice keeps one"
bad(call("add_sample_watch", "nope"))
for s in D.SAMPLE_WATCHES:
    ok(call("add_sample_watch", s["key"]))
assert len(call("list_watches")["watches"]) == len(D.SAMPLE_WATCHES)
bw = call("list_watches")["watches"][0]
paused = ok(call("set_watch_active", bw["id"], False))["watch"]
assert paused["active"] is False and sum(paused["counts"].values()) == 0, "a paused watch files nothing"
assert sum(ok(call("set_watch_active", bw["id"], True))["watch"]["counts"].values()) > 0
ed = ok(call("save_watch", dict(bw, radius=2000), bw["id"]))
assert ed["watch"]["radius"] == 2000 and ed["found"] >= r1["found"]
ok(call("delete_watch", bw["id"]))
ok(call("delete_watch", bw["id"]), "deleting twice is fine")
as_user(ana)
assert call("get_docket")["counts"]["saved"] == 1, "bob's changes never touch ana's docket"

# ---------------------------------------------------------------------------------- the clerk's desk (admin)
paper_meta = {"city": "mtl", "kind": "agenda", "body": "Conseil d'arrondissement (test)", "title": "Ordre du jour (test)",
              "published": now.date().isoformat(), "pages": 12}
TEXT = ("Conseil d'arrondissement\n\n20.01 Demande de permis de café-terrasse de 24 places devant le 4530, rue Saint-Denis. "
        "Les commentaires sont reçus jusqu'au 15 janvier 2027.\n\n40.02 Travaux de réfection de chaussée sur l'avenue du Mont-Royal Est. "
        "Entrave prévue en février.\n\n90.01 Levée de la séance.")
for fn, args in [("reader_status", ()), ("read_paper", (paper_meta, TEXT)), ("publish_paper", (paper_meta, TEXT, [])),
                 ("list_papers_admin", ()), ("delete_paper", ("x",))]:
    assert denied(fn, *args), fn
as_user(admin)
st = call("reader_status")
assert st["claude"] is False and st["model"]
bad(call("read_paper", dict(paper_meta, city="paris"), TEXT))
bad(call("read_paper", dict(paper_meta, title="x"), TEXT))
bad(call("read_paper", dict(paper_meta, source_url="ftp://x"), TEXT))
bad(call("read_paper", paper_meta, "too short"))
bad(call("read_paper", paper_meta, "Nothing at all about any place or topic here, only words and more words. " * 3))
rd = ok(call("read_paper", paper_meta, TEXT))
assert rd["by"] == "rules" and len(rd["drafts"]) >= 2, rd
dr = {d["topic"]: d for d in rd["drafts"]}
assert "terraces" in dr and dr["terraces"]["located"] and dr["terraces"]["deadline"] == "2027-01-15", dr.get("terraces")
assert "roadworks" in dr
bad(call("publish_paper", paper_meta, TEXT, [dict(d, keep=False) for d in rd["drafts"]]), "keep at least one")
n_before = len(T.findings.search())
pub = ok(call("publish_paper", paper_meta, TEXT, rd["drafts"]))
assert pub["findings"] == len(rd["drafts"]) and len(T.findings.search()) == n_before + len(rd["drafts"])
assert pub["notices"] >= 1, "a new terrace next to ana's bistro reaches her docket at once"
new_ref = T.findings.search(paper=T.papers.get(title="Ordre du jour (test)"))[0]["ref"]
assert new_ref.startswith("HT-MTL-5"), new_ref
lp = call("list_papers_admin")["papers"]
assert lp[0]["title"] == "Ordre du jour (test)"
ok(call("delete_paper", lp[0]["id"]))
ok(call("delete_paper", lp[0]["id"]))
assert len(T.findings.search()) == n_before and not [n for n in T.notices.search() if n["finding"] is None]

# demo data: remove keeps people's own rows, reload keeps their flags
ov = call("admin_overview")
assert ov["papers"] == len(D.PAPERS) and ov["watches"] >= 2
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and len(T.findings.search()) == 0 and len(T.watches.search()) >= 2
as_user(None)
call("get_stats")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
assert len(T.places.search()) == len(D.PLACES), "the street gazetteer stays"
as_user(admin)
ok(call("demo_load"))
ok(call("demo_load"))
assert len(T.findings.search()) == len(D.FINDINGS), "reloading replaces the demo instead of doubling it"
as_user(ana)
dk = call("get_docket")
assert dk["counts"]["all"] > 0, "watches are re-judged after a reload"

# ---------------------------------------------------------------------------------- New Dawn: the seven new pages
def seed_real():
    """Two real papers with one file number, and one real finding at the same address without the number."""
    today = now.date()
    P = lambda key, ago, url: T.papers.add_row(city="mtl", body="Conseil d'arrondissement", kind="minutes", title="Procès-verbal %s" % key, title_en="", key=key,
                                               published=today - dt.timedelta(days=ago), pages=10, source_url=url, lang="fr", text="", reader="rules",
                                               findings_count=1, created=now, is_demo=False)
    a, b = P("real-a", 40, "https://example.com/a.pdf"), P("real-b", 3, "https://example.com/b.pdf")
    add = M["Reader"].add_finding
    base = dict(topic="terraces", address="4500 Rue Saint-Denis", lat=45.5243, lng=-73.5815, borough="Le Plateau-Mont-Royal", page=2, summary="s")
    x = add(a, dict(base, title="A terrace is requested", status="requested", excerpt="Dossier 1269999001 : une demande de terrasse.", hit="une demande de terrasse"))
    y = add(b, dict(base, title="A terrace is granted", status="granted", excerpt="Dossier 1269999001 : la terrasse est accordée du 1er mai 2027 au 31 octobre 2027.",
                    hit="la terrasse est accordée", deadline=today + dt.timedelta(days=5)))
    z = add(b, dict(base, title="Another notice there", status="under_review", excerpt="Une affaire au 4500, rue Saint-Denis.", hit="Une affaire"))
    return x, y, z


as_user(None)
E = anvil.server.ENDPOINTS
blk = call("get_block")
assert blk["demo"] and len(blk["flags"]) == len(M["Street"].BLOCK_REFS) and any(f["starts"] for f in blk["flags"]), blk
# a demo file from request to decision, by number; same address elsewhere is only "may be"
c = ok(call("get_case", "HT-MTL-0401"))
assert c["trail"]["decided"] and c["trail"]["outcome_ref"] == "HT-MTL-0470" and c["trail"]["outcome"].startswith("Granted"), c["trail"]
c = ok(call("get_case", "HT-MTL-0417"))
assert c["trail"]["outcome"] == "No decision found yet." and c["case"]["source"]["sentence"] and c["howto"]["steps"]
c = ok(call("get_case", "HT-RIX-0481"))
assert not c["trail"]["decided"] and [m["ref"] for m in c["trail"]["maybe"]] == ["HT-RIX-0503"], c["trail"]
c = ok(call("get_case", "HT-RIX-0482"))
assert c["trail"]["outcome_ref"] == "HT-RIX-0550"
assert "HT-MTL-0403" in [s["ref"] for s in ok(call("get_case", "HT-MTL-0460"))["trail"]["steps"]]
c = ok(call("get_case", "HT-MTL-0472"))["case"]
assert "observations" in c["deadline_line"] and "{d" not in c["excerpt"] + T.papers.get(key="mtl-plateau-latest")["text"], c["deadline_line"]
assert ok(call("get_case", "HT-MTL-0470"))["corrections"][0]["demo"]
for ref in ("HT-MTL-0471", "HT-MTL-0402", "HT-RIX-0551"):
    s, e, line = M["Sources"].work_dates(T.findings.get(ref=ref))
    assert s and e and s < e and line, ref
assert len(ok(call("get_steps"))["guides"]) == sum(len(x) for x in M["HowTo"].GUIDES.values())

# the street page: demo papers never on it
d = ok(call("street_letter", "mtl", "4466 Rue Saint-Denis"))
assert d["items"] == [] and d["total"] == 0 and d["not_covered"]
bad(call("street_letter", "mtl", "12 Nowhere Road"))
assert ok(call("street_letter", "mtl", "12 Nowhere Road", 45.52, -73.58))["exact"]
x, y, z = seed_real()
d = ok(call("street_letter", "mtl", "4466 Rue Saint-Denis"))
assert d["total"] == 3 and not any(i["demo"] for i in d["items"]) and d["entered"]
t = ok(call("get_case", x["ref"]))["trail"]
assert [s["ref"] for s in t["steps"]] == [x["ref"], y["ref"]] and [m["ref"] for m in t["maybe"]] == [z["ref"]] and t["decided"]
assert ok(call("get_case", z["ref"]))["trail"]["outcome"] == "No decision found yet.", "an address match never decides"

# borough pages
hoods = call("list_hoods")["cities"]
assert next(h for h in hoods[0]["hoods"] if h["slug"] == "le-plateau-mont-royal")["count"] == 3, hoods
h = ok(call("get_hood", "mtl", "le-plateau-mont-royal"))
assert len(h["items"]) == 3 and not any(i["demo"] for i in h["items"]) and h["next"] == ""
assert ok(call("get_hood", "mtl", "le-plateau-mont-royal", h["prev"]))["items"] == []
assert all(i["demo"] for i in ok(call("get_hood", "mtl", "le-plateau-mont-royal", "", True))["items"])
bad(call("get_hood", "mtl", "atlantis"))
page = M["Weekly"].week_page("mtl", "le-plateau-mont-royal")
assert page.status == 200 and "og:title" in page.body and "fictional" not in page.body and "https://example.com/b.pdf" in page.body
assert M["Weekly"].week_page("mtl", "<script>").status == 404
assert "Nothing in these seven days" in M["Weekly"].week_page_dated("rix", "vecriga", "2020-01-07").body

# a misreading: one tap, no name kept; the correction is public
r = ok(call("report_misreading", x["ref"], "summary"))
ok(call("add_report_detail", r["report"], "It was 12 seats"))
bad(call("report_misreading", x["ref"], "nonsense"))
as_user(ana)
bad(call("add_report_detail", r["report"], "not mine"))
for fn in (("list_misreadings",), ("correct_finding", x["ref"], {}), ("close_misreading", r["report"]), ("get_for_correction", x["ref"]),
           ("weekly_mail_state",), ("weekly_mail_preview",), ("weekly_mail_switch", True), ("weekly_mail_send",)):
    assert denied(*fn), fn
as_user(admin)
m = call("list_misreadings")
assert m["open"] == 1 and m["items"][0]["detail"] == "It was 12 seats" and "email" not in json.dumps(m)
ok(call("get_for_correction", x["ref"]))
bad(call("correct_finding", x["ref"], {"summary": "s"}))
bad(call("correct_finding", x["ref"], {"excerpt": "changed"}), "the quoted passage can't be edited")
ok(call("correct_finding", x["ref"], {"summary": "12 seats are asked for."}, "Read again", False, r["report"]))
ok(call("correct_finding", x["ref"], {"summary": "Twelve seats."}, "A name was printed", True))
cs = ok(call("get_case", x["ref"]))["corrections"]
assert len(cs) == 2 and all(k["hidden"] and not k["old"] for k in cs) and call("list_misreadings")["open"] == 0, cs

# a private name leaves the passage, the paper and earlier corrections; the public only sees that it happened
assert len(call("get_case", x["ref"])["corrections"]) == 2
xrow = T.findings.get(ref=x["ref"])
was_excerpt, was_hit = xrow["excerpt"], xrow["hit"]
xrow["excerpt"] = "Demande de Jeanne  Exemple. " + (was_excerpt or "")
xrow["paper"]["text"] = "JEANNE EXEMPLE demande " + (xrow["paper"]["text"] or "")
bad(call("remove_name", x["ref"], "Somebody Else"), "a name that isn't there")
bad(call("remove_name", x["ref"], "12"))
ok(call("remove_name", x["ref"], "Jeanne Exemple", "Asked by Jeanne Exemple"))
cj = json.dumps([call("get_case", x["ref"]), call("get_corrections"), xrow["paper"]["text"], xrow["search"]], default=str).lower()
assert "jeanne" not in cj and "name removed" in cj, cj[:400]
as_user(ana)
assert denied("remove_name", x["ref"], "Jeanne Exemple")
as_user(admin)

# follow a file: something new shows once
as_user(ana)
n0 = len(call("get_docket")["news"])
ok(call("follow_case", x["ref"]))
assert len(call("get_docket")["news"]) == n0
M["Reader"].add_finding(T.papers.get(key="real-b"), dict(title="The terrace is refused after all", topic="terraces", status="refused", address="", lat=None, lng=None,
                                                         borough="", page=1, summary="s", excerpt="Dossier 1269999001 refusé.", hit="refusé"))
nw = call("get_docket")["news"]
assert len(nw) == n0 + 1 and nw[0]["new"] == 1, nw
ok(call("see_follow", x["ref"]))
assert len(call("get_docket")["news"]) == n0
as_user(bob)
assert call("list_follows")["files"] == [], "following is private"
as_user(ana)
ok(call("unfollow", x["ref"]))

# the calendar address
url = ok(call("make_feed"))["url"]
key = url.rsplit("/", 1)[1]
r = E["/calendar/:key"](key=key)
assert r.status == 200 and "BEGIN:VCALENDAR" in r.body and ana["email"] not in r.body and all(len(k.encode()) <= 75 for k in r.body.split("\r\n"))
ok(call("make_feed"))
assert E["/calendar/:key"](key=key).status == 404 and E["/calendar/:key"](key="").status == 404
ok(call("stop_feed"))
assert call("get_feed")["url"] == ""

# the weekly view
wk = ok(call("get_week"))
assert wk["watch"] and [s["key"] for s in wk["sections"]] == ["terraces", "roadworks", "liquor", "rivals"], wk
assert any(s["items"] for s in wk["sections"])
assert M["Weekly"].csv_line(["=1+1", 'a"b']) == '"\'=1+1","a""b"'
as_user(bob)
assert (call("get_week", wk["watch"]["id"])["watch"] or {}).get("id") != wk["watch"]["id"], "nobody opens another person's watch"
bad(call("week_csv", wk["watch"]["id"]))
as_user(ana)
ok(call("set_weekly", True))
as_user(admin)
bad(call("weekly_mail_send"), "off until switched on")
M["common"].set_setting("weekly_mail", {})
bad(call("weekly_mail_switch", True, "Addanapp, 1 Main Street"), "preview first")
ok(call("weekly_mail_preview"))
bad(call("weekly_mail_switch", True, ""))
ok(call("weekly_mail_switch", True, "Addanapp, 1 Main Street, Montréal"))
SENT = []
import anvil.email  # noqa: E402
_send, anvil.email.send = anvil.email.send, lambda **k: SENT.append(k)
assert ok(call("weekly_mail_send"))["sent"] == 1 and SENT[0]["to"] == ana["email"] and "ictional" not in SENT[0]["text"] and "1 Main Street" in SENT[0]["text"], SENT
assert ok(call("weekly_mail_send"))["sent"] == 0, "one mail a week"
stop = SENT[0]["text"].split("/weekly/stop/")[1].split()[0]
assert E["/weekly/stop/:key"](key=stop).status == 200 and not T.member_prefs.get(user=ana)["weekly"]
anvil.email.send = _send
ok(call("weekly_mail_switch", False))

# clients
as_user(ana)
c1 = ok(call("save_client", "Maple Homes", "", 500))["client"]
r = ok(call("add_places", c1["id"], "mtl", "4466 Rue Saint-Denis\n4466 Rue Saint-Denis\n9 Unknown Lane"))
assert r["added"] == 2 and r["unknown"] == 1
g = ok(call("get_client", c1["id"], "365"))
assert g["findings"] > 0 and g["places"][1]["placed"] is False, g
ok(call("set_place_pin", g["places"][1]["id"], 45.52, -73.58))
bad(call("set_place_pin", g["places"][1]["id"], 0, 0))
f = ok(call("client_csv", c1["id"], "365"))
assert "Fictional example" in f["csv"] and "4466 Rue Saint-Denis" in f["csv"]
as_user(bob)
for fn in (("get_client", c1["id"]), ("client_csv", c1["id"]), ("delete_client", c1["id"]), ("add_places", c1["id"], "mtl", "x y z"),
           ("set_place_pin", g["places"][1]["id"], 45.52, -73.58), ("delete_place", g["places"][1]["id"]), ("save_client", "Hers", "", 300, c1["id"])):
    bad(call(*fn), fn)
# with payments on, the free edges hold and nothing public closes
_un, M["Lifetime"].unlocked = M["Lifetime"].unlocked, lambda *a, **k: False
as_user(ana)
assert call("save_client", "Second", "", 300).get("locked") and call("add_places", c1["id"], "mtl", "1 Rue Masson\n2 Rue Masson").get("locked")
assert call("week_csv", wk["watch"]["id"]).get("locked") and call("get_week", "", wk["prev"]).get("locked") and ok(call("get_week"))
assert call("street_letters", "mtl", "1 Rue Masson").get("locked") and ok(call("client_csv", c1["id"]))
as_user(None)
for fn in (("street_letter", "mtl", "1 Rue Masson"), ("get_case", x["ref"]), ("get_steps",), ("get_hood", "mtl", "outremont")):
    ok(call(*fn), fn)
M["Lifetime"].unlocked = _un
as_user(ana)
assert len(ok(call("street_letters", "mtl", "1 Rue Masson\n9 Unknown Lane"))["unknown"]) == 1
ok(call("delete_client", c1["id"]))
assert len(T.client_places.search()) == 0
for r in list(T.findings.search(is_demo=False)) + list(T.papers.search(is_demo=False)):
    for n in T.notices.search(finding=r) if "excerpt" in dict(r) else []:
        n.delete()
    r.delete()

# ---------------------------------------------------------------------------------- the morning run's upload door
def post(body, key):
    anvil.server.request.headers = {"X-Intake-Key": key} if key else {}
    anvil.server.request.body = json.dumps(body)
    r = anvil.server.ENDPOINTS["/intake/paper"]()
    return r.status, json.loads(r.body)


for fn in ("intake_status", "intake_key_create", "intake_key_remove"):
    assert denied(fn), fn + " is for admins"
as_user(admin)
key1 = ok(call("intake_key_create"))["key"]
assert key1 not in json.dumps(T.app_settings.get(key="intake_key")["value"]), "only the key's hash is stored"
as_user(None)
door = {"paper": {"key": "mtl-avis:1", "city": "mtl", "kind": "notice", "title": "Avis public", "title_en": "Public notice",
                  "body": "Verdun", "published": "2026-12-17", "pages": 3, "lang": "fr", "text": "x",
                  "source_url": "http://example.com/a.pdf"},
        "findings": [{"title": "Offices replace four homes", "summary": "s", "topic": "zoning", "status": "proposed",
                      "address": "3782, rue Wellington", "lat": 45.46, "lng": -73.567, "borough": "Verdun", "excerpt": "e",
                      "hit": "e", "hearing": "2027-01-11", "facts": [["Lot", "1 153 476"], "junk"]},
                     {"title": "A point in the sea", "topic": "zoning", "status": "proposed", "lat": 0, "lng": 0}]}
n0 = len(T.papers.search())
assert post(door, "")[0] == 401 and post(door, "ht_wrong")[0] == 401 and len(T.papers.search()) == n0
st, r = post(door, key1)
assert st == 200 and r["findings"] == 2, r
assert post(door, key1)[1]["findings"] == 0 and len(T.papers.search()) == n0 + 1, "the same paper twice is one paper"
p = T.papers.get(key="mtl-avis:1")
fs = {f["title"]: f for f in T.findings.search(paper=p)}
assert fs["Offices replace four homes"]["hearing"] == dt.date(2027, 1, 11) and fs["A point in the sea"]["lat"] is None
more = dict(door, paper=dict(door["paper"], text="y"), findings=[dict(door["findings"][0], title="A second batch")])
assert post(more, key1)[1]["findings"] == 1 and p["findings_count"] == 3 and p["text"] == "x\n\ny", "a second batch joins the paper"
assert post(dict(door, paper=dict(door["paper"], key="mtl-avis:2")), key1)[0] == 200
for broken in ({}, {"paper": {}}, dict(door, findings=[]), dict(door, findings=["x"]),
               dict(door, paper=dict(door["paper"], key="mtl-avis:3", city="paris")),
               dict(door, paper=dict(door["paper"], key="mtl-avis:3"), findings=[{"title": "No topic here"}])):
    assert post(broken, key1)[0] == 400, broken
as_user(admin)
assert call("intake_status")["papers"] == 2
key2 = ok(call("intake_key_create"))["key"]
assert post(door, key1)[0] == 401 and post(door, key2)[0] == 200, "a new key replaces the old one"
# the clerk's corrections survive the same paper being sent again
f0 = fs["Offices replace four homes"]
ok(call("correct_finding", f0["ref"], {"title": "Offices would replace four homes"}))
assert post(door, key2)[1]["findings"] == 0 and p["findings_count"] == 3, "a corrected title isn't a new finding"
f0["excerpt"] = "Jeanne Exemple demande"
ok(call("remove_name", f0["ref"], "Jeanne Exemple"))
back = dict(door, findings=[dict(door["findings"][0], title="Jeanne Exemple asks", excerpt="Jeanne Exemple demande")], paper=dict(door["paper"], text="Jeanne Exemple"))
assert post(back, key2)[1]["findings"] == 0 and "Jeanne" not in p["text"], "a removed name stays out"
ok(call("intake_key_remove"))
assert post(door, key2)[0] == 401
assert M["Gazette"].base_borough("Le Plateau-Mont-Royal (Mile End)") == "Le Plateau-Mont-Royal"

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- schema check (App Board): names only, never data
r = anvil.server.ENDPOINTS["/schema-check"](tables="users, findings,no_such_table")
json.dumps(r)
assert "email" in r["tables"]["users"] and "title" in r["tables"]["findings"] and r["tables"]["no_such_table"] is None, r

# the unlock's price is written in dollars (Lifetime.py multiplies by 100): 4900 would charge $4,900
assert 5 <= float(re.search(r"(?m)^PRICE = ([\d.]+)", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "server_code", "lifetime_config.py"), encoding="utf-8").read()).group(1)) <= 200, "PRICE is in dollars"

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "get_me", "session_ping", "submit_feedback", "get_meta", "get_stats", "get_record", "get_case", "get_paper", "get_map", "get_hearings", "case_ics", "draft_letter", "legal_state", "legal_accept", "lifetime_status", "lifetime_confirm", "get_steps", "report_misreading", "add_report_detail", "get_corrections", "find_address", "street_letter", "get_block", "list_hoods", "get_hood", "subscription_status", "subscription_confirm", "items_status", "items_checkout", "items_confirm"}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
