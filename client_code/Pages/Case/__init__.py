import anvil.js
from anvil import *

from ._anvil_designer import CaseTemplate
from ... import ht, router, state


class Case(CaseTemplate):
    """#case/<finding id> (Operate): one finding in full. The plain summary, the original sentence highlighted on its
    page, what happened next (papers with the same file number), what you can do (letter, steps, calendar, save), corrections, and,
    signed in, why it reaches you and your note."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.fid = args[0] if args else ""
        self.case = {}
        self.mine = {}
        self.leaf.add_event_handler("open_case", self._open)
        r = state.call_quiet("get_case", self.fid) if self.fid else None
        found = bool(r and r.get("ok"))
        self.missing.visible = not found
        self.ref.visible = found
        if not found:
            self.title.text = "Case not found"
            for c in (self.topic, self.status, self.demo, self.stamp, self.where):
                c.visible = False
            self.crumb_ref.text = ""
            self._hide_body()
            return
        self.case, self.mine = r["case"], r.get("mine") or {}
        self.r = r
        self.follow_button.tag.on = r["following"]
        state.live(self.follow_note)
        self._fill(r["near"])
        self._file(r)

    def _hide_body(self):
        self.grid.visible = False

    def _fill(self, near):
        c, mine = self.case, self.mine
        self.crumb_ref.text = c["ref"]
        self.ref.text = " · ".join([c["ref"], c["city_label"], ht.long_date(c["published"])])
        self.topic.text = c["topic_label"]
        self.status.text = c["status_label"]
        self.demo.visible = c["demo"]
        self.title.text = c["title"]
        self.where.text = " · ".join([x for x in (c["address"], c["borough"]) if x])
        self.summary.text = c["summary"]
        for day, text, row, label, line, quote in (
                (c["deadline"], c["deadline_text"], self.deadline_row, self.deadline, self.deadline_line, self.deadline_q),
                (c["hearing"], c["hearing_text"], self.hearing_row, self.hearing, self.hearing_line, self.hearing_q)):
            row.visible = bool(day)
            if day:
                said = c["deadline_line"] if label is self.deadline else c["hearing_line"]
                label.text = "%s, %s" % (text, ht.long_date(day)) if ht.long_date(day) else text
                line.text = "“%s”" % said if said else "The sentence with this date isn't in the quoted passage. Check the paper before you rely on it."
                state.set_attr(quote, "lang", (c.get("paper") or {}).get("lang") if said else "en")
        self.dates.visible = bool(c["deadline"] or c["hearing"])
        p = c.get("paper") or {}
        self.page.text = ("p. %d of %d" % (c["page"], p.get("pages") or c["page"])) if c["page"] else ""
        self.paper_title.text = " · ".join([x for x in (p.get("body"), p.get("title")) if x])
        state.set_attr(self.quote, "lang", p.get("lang") or "en")
        self.ex_before.text, self.ex_hit.text, self.ex_after.text = c["ex_before"], c["ex_hit"], c["ex_after"]
        if p.get("id"):
            state.set_attr(self.paper_link, "href", router.href("paper", p["id"]))
        self.paper_link.visible = bool(p.get("id"))
        self.source_link.visible = bool(p.get("source_url"))
        if p.get("source_url"):
            state.set_attr(self.source_link, "href", p["source_url"])
        self.facts_panel.items = c["facts"]
        self.facts_sec.visible = bool(c["facts"])
        self.action.text = c["action"] or "Nothing to do unless it concerns you."
        self.contact.text = ("Write to: %s" % c["contact"]) if c["contact"] else ""
        self.contact.visible = bool(c["contact"])
        self.ics_button.visible = bool(c["deadline"] or c["hearing"])
        me = state.me()
        has_notice = bool(mine and mine.get("notice_id"))
        self.stamp.visible = has_notice
        if has_notice:
            self.stamp.level = mine["level"]
            self.why_watch.text = "Your watch: %s" % mine["watch_name"]
            self.reasons_panel.items = [{"text": t} for t in mine["reasons"]]
            self.note_box.text = mine["note"]
        self.why_sec.visible = has_notice
        self.guest_sec.visible = not has_notice
        if me and not has_notice:
            self.guest_text.text = ("None of your watches reaches this case." if mine and mine.get("watching")
                                    else "You have no watches yet. File one on your address.")
            self.guest_link_text.text = "Your watches"
            state.set_attr(self.guest_link, "href", "#watches")
        self.note_sec.visible = has_notice
        self.save_button.visible = has_notice
        self._saved_look()
        self.map_sec.visible = c["lat"] is not None
        if c["lat"] is not None:
            self.leaf.show({"center": [c["lat"], c["lng"]], "focus": {"lat": c["lat"], "lng": c["lng"], "zoom": 16},
                            "pins": [{"id": c["id"], "lat": c["lat"], "lng": c["lng"], "title": c["title"],
                                      "ref": c["ref"], "address": c["address"], "topic_label": c["topic_label"],
                                      "level": (mine or {}).get("level", "") if has_notice else ""}],
                            "watches": []})
        self.near_panel.items = near
        self.near_sec.visible = bool(near)

    def _file(self, r):
        """What happened next, the steps for this kind of file, the corrections."""
        t, h = r["trail"], r["howto"]
        self.outcome.text = t["outcome"]
        self.outcome.role = ["hn-outcome", "is-decided"] if t["decided"] else ["hn-outcome"]
        steps = t["steps"] + t["maybe"]
        self.steps_panel.items = steps if len(steps) > 1 else []
        self.steps_panel.visible = len(steps) > 1
        self._follow_look()
        self.how_title.text = "How to object or support: %s" % (h["title"][0].lower() + h["title"][1:])
        self.how_panel.items = h["steps"]
        self.how_note.text = "%s Official pages read on %s. Not legal advice." % (h["unclear"], ht.long_date(h["checked"]))
        state.set_attr(self.how_link, "href", router.href("steps", h["city"], h["kind"]))
        self.cor_panel.items = r["corrections"]
        self.cor_sec.visible = bool(r["corrections"])
        self.correct_button.visible = state.is_admin()

    def _follow_look(self):
        on = self.follow_button.tag.on
        self.follow_button.text = "You follow this file" if on else "Tell me what happens next"
        self.follow_button.role = ["btn", "ic-eye", "on"] if on else ["btn", "ic-eye"]
        state.set_control_attr(self.follow_button, "aria-pressed", "true" if on else "false")
        numbers = self.r["trail"]["numbers"]
        self.follow_note.text = ("Your docket shows the next paper of this file. " if on else "") + (
            "Papers are joined by file number %s." % numbers[0] if numbers else
            "This paper prints no file number, so a later one can only be matched by its address.")

    @handle("follow_button", "click")
    def follow_button_click(self, **event_args):
        if not state.me():
            router.remember_after(anvil.js.window.location.hash)
            router.go("auth", "signup")
            return
        r = state.call("follow_case", self.case["ref"], not self.follow_button.tag.on)
        if r:
            self.follow_button.tag.on = r["following"]
            self._follow_look()

    @handle("report_button", "click")
    def report_button_click(self, **event_args):
        from ...Dialogs.Misreading import Misreading
        alert(Misreading(ref=self.case["ref"]), buttons=[], role="app-dialog")

    @handle("correct_button", "click")
    def correct_button_click(self, **event_args):
        from ...Dialogs.CorrectFinding import CorrectFinding
        if alert(CorrectFinding(ref=self.case["ref"]), buttons=[], role="app-dialog", large=True):
            router.show()

    def _saved_look(self):
        saved = bool(self.mine and self.mine.get("saved"))
        self.save_button.text = "Saved to binder" if saved else "Save to binder"
        self.save_button.role = ["btn", "ic-bookmark", "on"] if saved else ["btn", "ic-bookmark"]
        state.set_control_attr(self.save_button, "aria-pressed", "true" if saved else "false")

    @handle("letter_button", "click")
    def letter_button_click(self, **event_args):
        from ...Dialogs.Letter import Letter
        alert(Letter(case=self.case), buttons=[], role="app-dialog", large=True)

    @handle("ics_button", "click")
    def ics_button_click(self, **event_args):
        r = state.call("case_ics", self.case["id"])
        if r:
            ht.download_text(r["ics"], r["filename"], "text/calendar")
            state.toast("Calendar file downloaded: open it to add the dates.", "ok")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        flag = not self.mine.get("saved")
        r = state.call("set_saved", self.mine["notice_id"], flag)
        if r:
            self.mine["saved"] = r["saved"]
            self._saved_look()
            state.toast("Saved to your binder." if r["saved"] else "Removed from your binder.", "ok")

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        here = anvil.js.window.location
        url = str(here.origin) + str(here.pathname) + router.href("case", self.case["ref"])
        state.toast("Link copied." if ht.copy_text(url) else url, "ok")

    @handle("note_button", "click")
    def note_button_click(self, **event_args):
        r = state.call("set_note", self.mine["notice_id"], self.note_box.text or "")
        if r:
            self.note_state.text = "Saved."
            state.live(self.note_state)

    def _open(self, finding_id, **event_args):
        if finding_id != self.fid:
            router.go("case", finding_id)
