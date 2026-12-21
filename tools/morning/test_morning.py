"""python -m morning.test_morning (from tools, with the morning venv): the parsers, the checks and the run, without the internet."""
import ast
import os
import pathlib
import sys
import tempfile

os.environ["HT_HOME"] = tempfile.mkdtemp()
from . import base, checks, places, reader, run, site_api, sources  # noqa: E402

# the lists match the website's
tree = ast.parse((pathlib.Path(__file__).parents[2] / "server_code" / "Gazette.py").read_text(encoding="utf-8"))
site = {t.id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
        if isinstance(t, ast.Name) and t.id in ("TOPICS", "STATUS_LABEL")}
assert set(reader.TOPICS) == {k for k, _ in site["TOPICS"]} and set(reader.STATUSES) == set(site["STATUS_LABEL"])

# Montréal notices
A = "<li class='pdf'><a href='http://x/pdfav%d.pdf'>%s</a> [1 ko]<br><strong>%s</strong></li>"
av = sources.Avis.parse("<div id='print'><h2>17 d&eacute;cembre 2026</h2><ul>" + A % (1, "Consultation publique_3782, rue Wellington", "Verdun")
                        + A % (2, "Éviction - 17 décembre 2026", "Saint-Laurent") + A % (3, "Calendrier des séances 2027", "Lachine") + "</ul></div>")
assert [(p["key"], p["published"], p["borough"]) for p in av][0] == ("mtl-avis:1", "2026-12-17", "Verdun")
assert not av[0]["skip"] and "private" in av[1]["skip"] and av[2]["skip"] == "routine"

# Montréal sittings
S = ("<p>Décembre 2026</p><li class='hub-calendar__day'><h3 class='hub-calendar__day-header'>Mercredi 9</h3>"
     "<a href='/conseils-decisionnels/conseil-darrondissement-du-plateau-mont-royal'><div class='list-group-surtitle'>%s</div>"
     "<h3>Conseil d'arrondissement du Plateau-Mont-Royal</h3><span class='list-group-indicators-label'>18 h 30</span></a></li>")
assert sources.Council.parse(S % "Séance ordinaire")[0]["code"] == "CA_Pmr"
assert sources.Council.parse(S % "Séance ordinaire")[0]["hour"] == "18h30" and not sources.Council.parse(S % "Séance extraordinaire")

# the gazette: Riga only, no private notices
G = ("<div class='laidiensNav'><a id='left' href='https://www.vestnesis.lv/laidiens/2026/12/17/nr/243'>x</a><div class='date'>18.12.2026.</div></div>"
     "<a class='innerItem' href='https://www.vestnesis.lv/op/2026/244.9'><div class='title'>Par X</div><div class='subTitle'>Rīgas domes saistošie noteikumi Nr. 1</div></a>"
     "<a class='innerItem' href='https://www.vestnesis.lv/op/2026/244.8'><div class='title'>Par Jūrmalu</div><div class='subTitle'>Jūrmalas domes lēmums</div></a>"
     "<a class='innerItem' href='https://www.vestnesis.lv/op/2026/244.IZ6'><div class='title'>Rīgas pilsētas dzīvoklis</div></a>")
day, prev, items = sources.Gazette.parse(G)
assert day.isoformat() == "2026-12-18" and prev.endswith("243") and [i["key"] for i in items] == ["rix-op:2026/244.9"] and items[0]["kind"] == "bylaw"


# Riga cases: no work inside flats, no unfinished day
def case(day, name, kind="Jauna būvniecība"):
    return {"Lietas_izveidosanas_datums": day + "T00:00:00", "Objekta_nosaukums": name, "Buvniecibas_veids": kind, "Buvniecibas_iesnieguma_veids": "a",
            "Aktuala_stadija": "Iecere", "Buvniecibas_lietas_numurs": "BIS-1"}


cs = sources.Cases.group([case("2026-12-18", "Restorāna ēkas jaunbūve Krasta iela 101"), case("2026-12-18", "Dzīvokļa Nr.4 pārbūve", "Pārbūve"),
                          case("2026-12-18", "Istaba (Malēju iela 4A-34, Rīga)", "Pārbūve"), case("2026-12-18", "Fasāde", "Vienkāršota atjaunošana"),
                          case("2026-12-20", "Māja"), case("2026-11-01", "Māja")], "2026-12-10", "2026-12-20")
assert len(cs) == 1 and cs[0]["text"].count("Lietas numurs") == 1 and "Krasta" in cs[0]["text"]

# the checks
TEXT = ("[p1]\nAVIS PUBLIC\n[p2]\nLe projet vise le 3782, rue\nWellington et un emprunt de 1 050 000 $. "
        "L’assemblée publique aura lieu le 11 janvier 2027, à 18 h.\n")
PAPER = dict(av[0], context="")
RAW = {"title": "Offices planned at 3782 Wellington", "summary": "A loan of $1,050,000 is planned.", "action": "Come on January 11, 2027 at 6:30 p.m.",
       "topic": "zoning", "status": "proposed", "address": "3782, rue Wellington", "excerpt": "Le projet vise le 3782, rue Wellington et un emprunt de 1 050 000 $.",
       "hit": "vise le 3782, rue Wellington", "deadline": "", "hearing": "2027-01-11", "contact": "", "facts": [{"label": "Amount", "value": "$1.05M"}],
       "names_private_person": False, "unsure": ""}
d, doubts = checks.check(PAPER, TEXT, RAW)
assert doubts == [] and d["page"] == 2 and d["hearing"] == "2027-01-11" and d["borough"] == "Verdun", doubts


def doubt(**kw):
    return " ".join(checks.check(PAPER, TEXT, dict(RAW, **kw))[1])


assert "word for word" in doubt(excerpt="Le projet prévoit une tour de vingt étages au centre-ville.")
assert "2000000" in doubt(summary="A loan of $2,000,000 is planned.")
assert "hearing" in doubt(hearing="2027-01-12") and "unsure" in doubt(unsure="Which building?")
assert checks.check(PAPER, TEXT, dict(RAW, hearing="2026-12-01"))[0]["hearing"] == "", "a past sitting isn't a hearing to attend"
assert checks.check(PAPER, TEXT, dict(RAW, names_private_person=True))[0] is None
assert checks.date_printed(base.dt.date(2027, 1, 15), "līdz 2027. gada 15. janvārim") and checks.date_printed(base.dt.date(2026, 8, 1), "le 1er août 2026")

# addresses
k = places.street_key
assert k("mtl", "rue Sainte-Catherine Ouest") == ("rue", "sainte catherine", "o") and k("mtl", "1re Avenue") == ("avenue", "1re", "")
assert k("mtl", "chemin de la Côte-des-Neiges") == ("chemin", "cote neiges", "") and k("rix", "Viskaļu ielā")[1] == k("rix", "Viskaļu iela")[1]

# long papers are cut at pages
assert len(reader.chunks("[p1]\n" + "a" * 40000 + "[p2]\n" + "b" * 40000)) == 2 and "".join(reader.chunks(TEXT)) == TEXT


# the whole run, with the website and Claude faked
class Fake:
    id, name = "avis", "Fake"
    text = staticmethod(lambda p: (TEXT, 2))
    list = classmethod(lambda cls, store, since: [dict(PAPER, key="k:%d" % i, title="Paper %d" % i) for i in range(1, 5)] + [dict(av[1])])


sent, answers, down = [], {1: [RAW], 2: [], 3: [dict(RAW, unsure="garbled"), dict(RAW, title="A sure one")], 4: [dict(RAW, names_private_person=True)]}, [True]


def fake_read(meta, text):
    return "English", answers[int(meta["key"][-1])], ""


def fake_send(key, meta, findings):
    if down[0]:
        raise base.StepError("the website didn't answer")
    assert all("doubts" not in f for f in findings)
    sent.append(meta["key"])
    return {"findings": len(findings), "notices": 0}


sources.ALL[:], sources.BY_ID["avis"], reader.read = [Fake], Fake, fake_read
site_api.ping, site_api.send = lambda key: {}, fake_send
run.Places = type("P", (), {"ready": lambda s, log: None, "find": lambda s, c, a: (45.4, -73.5, "building")})
store, quiet = base.Store(), lambda s: None
r1 = run.run(log=quiet, store=store)
assert (r1.new, r1.read, r1.empty, r1.held, r1.sent) == (4, 4, 2, 1, 0) and len(r1.problems) == 2 and "last_complete" not in base.settings()
down[0] = False
r2 = run.run(log=quiet, store=store)
assert sorted(sent) == ["k:1", "k:3"] and r2.read == 0 and not r2.problems and base.settings()["last_complete"], "an upload that failed is sent next time, not re-read"
run.run(log=quiet, store=store)
assert len(sent) == 2, "a third run changes nothing"
w = store.waiting("held")
assert len(w) == 1 and w[0]["key"] == "k:3#held" and w[0]["meta"]["key"] == "k:3" and len(w[0]["findings"]) == 1, "only the doubtful one waits"


def limited(meta, text):
    raise reader.LimitReached("Claude's usage limit is reached")


store.add(dict(PAPER, key="k:9"))
Fake.list = classmethod(lambda cls, store, since: [])
reader.read = limited
r3 = run.run(log=quiet, store=store)
assert r3.problems and store.get("k:9")["state"] == "new" and store.get("k:9")["tries"] == 0, "the limit isn't the paper's fault"
print("ALL OK (morning run)")
