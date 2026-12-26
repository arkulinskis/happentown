"""How to object or support, step by step, per kind of file.

Every step names the official page it comes from and the day that page was read. Where no official page gives a route, the guide says so
instead of inventing one. The paper's own deadline always wins: the printed rules below are the general ones. Not legal advice.
To change a step: read the official page again, change the words, and change CHECKED.
"""
import re

import anvil.server

from . import common as C
from . import Gazette as G

CHECKED = "2026-12-26"
Q = "https://www.quebec.ca/habitation-territoire/amenagement-developpement-territoires/amenagement-territoire/guide-prise-decision-urbanisme"

SRC = {
    "mtl_vote": ("Montréal: approval by referendum (Mercier–Hochelaga-Maisonneuve)", "https://montreal.ca/articles/lapprobation-referendaire-mhm-107890"),
    "qc_vote": ("Québec: approval by referendum", Q + "/acteurs-processus/processus-approbation-referendaire"),
    "qc_demolition": ("Québec: demolition of buildings", Q + "/reglementation/demolition-immeubles"),
    "mtl_demolition": ("Montréal: demolition committee (Ahuntsic-Cartierville)", "https://montreal.ca/articles/comite-detude-des-demandes-dautorisation-de-demolition-dimmeubles-44062"),
    "qc_minor": ("Québec: minor exemptions", Q + "/reglementation/reglement-derogations-mineures"),
    "mtl_written": ("Montréal: written consultations (Mercier–Hochelaga-Maisonneuve)", "https://montreal.ca/articles/consultations-en-mode-virtuel-dans-mhm-5560"),
    "mtl_question": ("Montréal: ask the borough council a question", "https://montreal.ca/demarches/poser-une-question-au-conseil-darrondissement"),
    "racj": ("Régie des alcools, des courses et des jeux: how a permit is handled", "https://www.racj.gouv.qc.ca/alcool/traitement-lie-a-la-delivrance-dun-permis-dalcool"),
    "ocpm": ("Office de consultation publique de Montréal: give an opinion", "https://ocpm.qc.ca/fr/depot"),
    "mtl_consult": ("Montréal: how public consultations work", "https://montreal.ca/en/topics/how-public-consultations-work"),
    "rix_building": ("Riga: public consultation of a building project", "https://riga.lv/en/services/public-consultation-design-construction"),
    "lv_building": ("Latvia: rules on public consultation of building projects", "https://likumi.lv/ta/id/269978-buvniecibas-ieceres-publiskas-apspriesanas-kartiba"),
    "lv_plan": ("Latvia: rules on municipal spatial plans", "https://likumi.lv/ta/id/269842"),
    "lv_municipal": ("Latvia: Municipalities Law", "https://likumi.lv/ta/id/336956-pasvaldibu-likums"),
    "lv_appeal": ("Official Gazette portal: contesting a decision (explainer from 2015)", "https://lvportals.lv/skaidrojumi/274848-kas-ir-administrativais-akts-kad-un-ka-to-iespejams-apstridet-2015"),
    "lv_submission": ("Latvia: Law on Submissions", "https://likumi.lv/ta/id/164501-iesniegumu-likums"),
}

# city: kind: (title, when it fits, [(step, source key or "")], what we could not find)
GUIDES = {
    "mtl": {
        "zoning": ("A zoning change", "A bylaw that changes what may be built or done in a zone.", [
            ("Read the public notice for the file. It says which zones may ask for a vote and where to hand in the request.", "mtl_vote"),
            ("To ask that the change goes to a vote, sign a request with your neighbours: at least 12 signatures from one zone, or more than half when the zone has 21 eligible people or fewer.", "mtl_vote"),
            ("Hand it in within 8 days after the notice is published.", "qc_vote"),
            ("To speak for or against without a vote, go to the public consultation named in the notice.", "mtl_consult")],
            "Some changes can't be sent to a vote. Only the notice for the file says which parts can."),
        "demolition": ("A demolition", "A request to take down a building.", [
            ("Look for the notice on the building and on the borough's page.", "mtl_demolition"),
            ("Write your objection with your reasons to the borough clerk or secretary within 10 days after the notice is published, or after it is put up on the building when there is no published notice.", "qc_demolition"),
            ("The committee weighs the objections and decides at a public sitting.", "qc_demolition"),
            ("Anyone may ask the council to review the committee's decision within 30 days. This doesn't exist where the council itself is the committee.", "qc_demolition")],
            "We found no separate official form for supporting a demolition. A written comment to the same clerk is the closest route."),
        "exemption": ("A minor exemption", "A request to depart a little from the zoning rules on one lot.", [
            ("The borough publishes a notice at least 15 days before the sitting that decides.", "qc_minor"),
            ("Go to that sitting: any interested person may be heard by the council on the request.", "qc_minor"),
            ("Some boroughs also take written comments. One of them asks for your name, your address and the address of the project.", "mtl_written")],
            "Whether your borough takes written comments differs. Ask the borough's secretary before you count on it."),
        "liquor": ("A liquor permit or later hours", "Alcohol permits are decided by the Régie, not by the city.", [
            ("Read the notice of the request: the time limits run from its publication.", "racj"),
            ("To object, write to the Régie with your reasons within 30 days.", "racj"),
            ("To support a request that others oppose, write to the Régie within 45 days.", "racj"),
            ("If the borough itself is changing its rules on opening hours, ask your question at the borough council.", "mtl_question")],
            "A council paper about opening hours can be separate from the Régie's permit file. The paper says which one it is."),
        "hearing": ("A public hearing (OCPM)", "The Office de consultation publique listens and reports; the city decides.", [
            ("Read the file on the Office's site and note the last day for opinions. It differs per consultation.", "ocpm"),
            ("Send your opinion through the Office's page, as one file. Anonymous opinions aren't accepted and opinions are published.", "ocpm"),
            ("You can object, support or ask for changes, in your own words.", "mtl_consult")],
            "The Office's page for sending opinions doesn't print one general deadline. Go by the file."),
        "general": ("A terrace, roadworks or another borough file", "Files where we found no formal way to object.", [
            ("If the paper gives a day for written comments, write to the office it names before that day.", ""),
            ("Ask your question at the borough council. How and until when differs per borough.", "mtl_question"),
            ("Give the address, the file number and what it changes for you.", "")],
            "We found no official page that gives a right to object to a terrace permit or to roadworks in Montréal."),
    },
    "rix": {
        "building": ("A building project in public consultation", "Projects the building authority must show to the public first.", [
            ("Read the notice: it must give the last day and the place for your answer.", "lv_building"),
            ("The consultation runs for at least four calendar weeks.", "rix_building"),
            ("Answer with the questionnaire or a free-form letter, in person, electronically or by post. You can be for or against.", "rix_building")],
            "Most building permits have no public consultation. If the paper names none, use the steps for a decision already taken."),
        "plan": ("A local or detailed plan", "Plans that set what may be built on a piece of land.", [
            ("Find the notice of the public consultation. It says where and how to hand in proposals.", "lv_plan"),
            ("A local plan is open for at least 20 working days, a detailed plan for 15 to 30 working days.", "lv_plan"),
            ("Send your proposal or objection in writing before the last day, or say it at the public meeting.", "lv_plan")],
            "Before the consultation opens there is no formal deadline. A general submission is possible at any time."),
        "rules": ("Draft rules of the city council", "Binding rules, taxes and fees that apply to many people.", [
            ("The draft is published so people can give an opinion, for at least two weeks.", "lv_municipal"),
            ("Send your opinion to the address given with the draft.", "lv_municipal"),
            ("Some matters need a wider public consultation of at least 30 days.", "lv_municipal")],
            "Which address takes the opinions is printed with each draft. We don't guess it."),
        "decision": ("A decision already taken", "A permit or refusal you want to contest.", [
            ("Read the end of the decision: it says where and until when it can be contested.", "lv_appeal"),
            ("As a rule you have one month from the day it takes effect. Someone who wasn't told has one month from learning of it, and at most one year.", "lv_appeal"),
            ("Hand the challenge in at the office that took the decision.", "lv_appeal")],
            "The explainer we read is from 2015. The decision's own text comes first, and a lawyer can tell you if you have the right to contest."),
        "general": ("A terrace, roadworks or another city file", "Files where we found no formal way to object.", [
            ("Write a submission to the office named in the paper, with your name and address. It can be handed in on paper, electronically or in person.", "lv_submission"),
            ("Give the address, the file number and what it changes for you.", ""),
            ("The office must answer within 10 working days, or within one month when it has to look into the matter.", "lv_submission")],
            "We found no official page that gives a right to object to a summer terrace or to roadworks in Riga."),
    },
}
LANG = {"mtl": "In Montréal you can write in French or English; French is the city's working language.",
        "rix": "Riga's offices work in Latvian. The letter here can be started in Latvian."}


def guide(city, kind):
    title, fits, steps, unclear = GUIDES[city][kind]
    out = []
    for text, key in steps:
        label, url = SRC.get(key, ("", ""))
        out.append({"text": text, "source": label, "url": url})
    return {"city": city, "city_label": G.CITIES[city], "kind": kind, "title": title, "fits": fits, "steps": out, "unclear": unclear,
            "checked": CHECKED, "lang_note": LANG[city]}


def kind_of(f):
    words = G.fold(" ".join([f["title"] or "", f["summary"] or "", f["hit"] or ""]))
    body = G.fold((f["paper"]["body"] if f["paper"] is not None else "") or "")
    t = f["topic"]
    if f["city"] == "mtl":
        if "consultation publique" in body or "ocpm" in body:
            return "hearing"
        if re.search(r"demoli", words):
            return "demolition"
        if re.search(r"derogation mineure|minor (variance|exemption)", words):
            return "exemption"
        return {"zoning": "zoning", "liquor": "liquor"}.get(t, "general")
    if f["status"] in ("granted", "refused") and t in ("permits", "heritage", "liquor", "terraces", "zoning"):
        return "decision"
    if t == "zoning":
        return "plan"
    if t == "permits":
        return "building"
    if t in ("budget", "short_term", "housing") or f["status"] == "proposed" and t in ("noise", "heritage"):
        return "rules"
    return "general"


def for_finding(f):
    return guide(f["city"], kind_of(f))


@anvil.server.callable
def get_steps(city="", kind=""):
    """One guide, or every guide of both cities."""
    if city in GUIDES and kind in GUIDES[city]:
        return C.ok(guides=[guide(city, kind)])
    return C.ok(guides=[guide(c, k) for c in GUIDES for k in GUIDES[c]])
