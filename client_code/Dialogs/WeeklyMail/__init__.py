from anvil import *

from ._anvil_designer import WeeklyMailTemplate
from ... import state


class WeeklyMail(WeeklyMailTemplate):
    """Admin: preview, switch and send the weekly mail (Weekly.py). The server refuses to send while the switch is off."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.preview.visible = False
        state.live(self.line)
        self._show(state.call("weekly_mail_state"))

    def _show(self, s):
        self.s = s
        self.line.text = "%s. %s said yes, %d still to send this week." % ("Switched on" if s["on"] else "Switched off", state.plural(s["people"], "person", "people"), s["waiting"])
        self.postal_box.text = self.postal_box.text or s["postal"]
        self.switch_button.text = "Switch it off" if s["on"] else "Switch it on"
        self.switch_button.enabled = bool(s["on"] or s["previewed"])
        self.send_button.enabled = bool(s["on"] and s["waiting"])

    @handle("preview_button", "click")
    def preview_button_click(self, **event_args):
        r = state.call("weekly_mail_preview")
        if r:
            self.subject.text, self.body.text, self.preview.visible = r["subject"], r["text"], True
            self._show(r["state"])

    @handle("switch_button", "click")
    def switch_button_click(self, **event_args):
        r = state.call("weekly_mail_switch", not self.s["on"], self.postal_box.text or "")
        if r:
            self._show(r["state"])

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        if confirm("Send this week's mail to %s now?" % state.plural(self.s["waiting"], "person", "people"), buttons=[("Send", True), ("Not yet", False)]):
            r = state.call("weekly_mail_send")
            if r:
                state.toast("%d sent%s." % (r["sent"], ", %d failed" % r["failed"] if r["failed"] else ""), "error" if r["failed"] else "ok")
                self._show(r["state"])

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)
