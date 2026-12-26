import anvil.server
from anvil import *

from ._anvil_designer import CorrectFindingTemplate
from ... import state


class CorrectFinding(CorrectFindingTemplate):
    """Admin: change a finding's words and publish what changed (Misreadings.correct_finding). Closes with True when saved."""

    def __init__(self, ref="", report_id=None, private=False, **properties):
        super().__init__(**properties)
        self.ref, self.report_id = ref, report_id
        self.fields = {"title": self.f_title, "summary": self.f_summary, "deadline": self.f_deadline, "hearing": self.f_hearing,
                       "address": self.f_address, "contact": self.f_contact, "action": self.f_action}
        self.hide_box.checked = private
        r = state.call("get_for_correction", ref)
        self.save_button.enabled = bool(r)
        if not r:
            return
        self.was = r["values"]
        self.excerpt.text = r["excerpt"]
        self.f_status.items = [(a, b) for a, b in r["statuses"]]
        self.f_topic.items = [(a, b) for a, b in r["topics"]]
        self.f_status.selected_value, self.f_topic.selected_value = self.was["status"], self.was["topic"]
        for k, box in self.fields.items():
            box.text = self.was[k]

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        now = {k: (box.text or "") for k, box in self.fields.items()}
        now.update(status=self.f_status.selected_value, topic=self.f_topic.selected_value)
        changes = {k: v for k, v in now.items() if v != self.was[k]}
        name = (self.name_box.text or "").strip()
        if name:
            r = anvil.server.call("remove_name", self.ref, name, self.reason_box.text or "", self.report_id)
            if not r.get("ok") or not changes:
                self._done(r)
                return
            self.name_box.text = ""
        self._done(anvil.server.call("correct_finding", self.ref, changes, self.reason_box.text or "", bool(self.hide_box.checked), self.report_id))

    def _done(self, r):
        if not r.get("ok"):
            self.message.text, self.message.visible = r["error"], True
            return
        state.toast("Correction published on the case.", "ok")
        self.raise_event("x-close-alert", value=True)
