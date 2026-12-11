"""Check server_code/demo_content.py: every finding's paper, topic, status and place are valid, its highlighted
sentence is in its excerpt and its excerpt is in the paper's text, points sit inside their city, and every sample
watch reaches at least one finding. Run: python -I tools/content_check.py (check.py runs it too)."""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server_code"))
import demo_content as D  # noqa: E402

TOPICS = {"permits", "zoning", "terraces", "roadworks", "liquor", "short_term", "heritage", "trees", "noise", "budget",
          "housing", "transit"}
STATUS = {"requested", "proposed", "adopted", "granted", "refused", "scheduled", "under_review"}
KINDS = {"minutes", "agenda", "register", "bylaw", "notice"}
BOX = {"mtl": (45.40, 45.71, -73.98, -73.47), "rix": (56.85, 57.09, 23.93, 24.33)}


def dist(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c)
    x = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(x))


def main():
    errs = []
    papers = {p["key"]: p for p in D.PAPERS}
    for p in D.PAPERS:
        if p["kind"] not in KINDS:
            errs.append("paper %s: kind %s" % (p["key"], p["kind"]))
    refs = set()
    for f in D.FINDINGS:
        r = f.get("ref") or f["title"]
        p = papers.get(f["paper"])
        if p is None:
            errs.append("%s: no paper %s" % (r, f["paper"]))
            continue
        if f["topic"] not in TOPICS:
            errs.append("%s: topic %s" % (r, f["topic"]))
        if f["status"] not in STATUS:
            errs.append("%s: status %s" % (r, f["status"]))
        if f["hit"] not in f["excerpt"]:
            errs.append("%s: highlight not in excerpt" % r)
        if " ".join(f["excerpt"].split()) not in " ".join(p["text"].split()):
            errs.append("%s: excerpt not in the paper's text" % r)
        b = BOX[p["city"]]
        if not (b[0] <= f["lat"] <= b[1] and b[2] <= f["lng"] <= b[3]):
            errs.append("%s: point outside %s" % (r, p["city"]))
        if not 1 <= int(f["page"]) <= int(p["pages"]):
            errs.append("%s: page %s of %s" % (r, f["page"], p["pages"]))
        if f.get("ref") in refs:
            errs.append("%s: duplicate ref" % r)
        refs.add(f.get("ref"))
    for w in D.SAMPLE_WATCHES:
        near = [f for f in D.FINDINGS if papers[f["paper"]]["city"] == w["city"]
                and dist(w["lat"], w["lng"], f["lat"], f["lng"]) <= w["radius"] and f["topic"] in w["topics"]]
        if not near:
            errs.append("sample %s reaches no finding inside its circle" % w["key"])
    for e in errs:
        print("  ✗", e)
    print("%d papers, %d findings, %d streets, %d sample watches" % (len(D.PAPERS), len(D.FINDINGS), len(D.PLACES),
                                                                     len(D.SAMPLE_WATCHES)))
    print("CONTENT OK" if not errs else "CONTENT HAS %d PROBLEMS" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
