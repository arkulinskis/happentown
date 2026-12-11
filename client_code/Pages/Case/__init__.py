import anvil.js
from anvil import *

from ._anvil_designer import CaseTemplate
from ... import ht, router, state


class Case(CaseTemplate):
    """#case/<finding id> (Operate): one finding in full. The plain summary, the original sentence highlighted on its
    page, exhibits (facts), what you can do (letter, calendar, save), and, signed in, why it reaches you and your note."""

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
        self._fill(r["near"])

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
        self.deadline.text = c["deadline_text"]
        self.deadline.visible = bool(c["deadline_text"])
        self.hearing.text = c["hearing_text"]
        self.hearing.visible = bool(c["hearing_text"])
        self.dates.visible = bool(c["deadline_text"] or c["hearing_text"])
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
        url = anvil.js.window.location.href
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
