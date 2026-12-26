from anvil import *

from ._anvil_designer import MisreadingTemplate
from ... import state


class Misreading(MisreadingTemplate):
    """One tap reports what is wrong with a case; a line of detail can follow. Nothing about the reporter is stored."""

    def __init__(self, ref="", **properties):
        super().__init__(**properties)
        self.ref, self.report = ref, None
        self.done_part.visible = self.send_button.visible = False
        state.live(self.thanks)
        for what, btn in (("summary", self.b_summary), ("date", self.b_date), ("place", self.b_place), ("status", self.b_status),
                          ("private", self.b_private), ("other", self.b_other)):
            btn.tag.what = what
            btn.add_event_handler("click", self._send)

    def _send(self, sender, **event_args):
        r = state.call("report_misreading", self.ref, sender.tag.what)
        if r:
            self.report = r["report"]
            self.ask.visible = False
            self.done_part.visible = self.send_button.visible = True
            state.focus(self.detail_box)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        if (self.detail_box.text or "").strip() and state.call("add_report_detail", self.report, self.detail_box.text):
            state.toast("Added to your report.", "ok")
        self.raise_event("x-close-alert", value=True)

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=bool(self.report))
