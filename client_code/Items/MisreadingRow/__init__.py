from anvil import *

from ._anvil_designer import MisreadingRowTemplate
from ... import router, state


class MisreadingRow(MisreadingRowTemplate):
    """A reported misreading on the clerk's desk. item = a row of list_misreadings. Raises x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", None if it["gone"] else router.href("case", it["ref"]))
        self.line.text = "%s · %s · %s" % (it["what"], it["ref"], state.ago(it["created"]))
        self.detail.visible = bool(it["detail"])
        self.fix_button.visible = not it["gone"]

    @handle("fix_button", "click")
    def fix_button_click(self, **event_args):
        from ...Dialogs.CorrectFinding import CorrectFinding
        if alert(CorrectFinding(ref=self.item["ref"], report_id=self.item["id"], private=self.item["private"]), buttons=[], role="app-dialog", large=True):
            self.parent.raise_event("x-changed")

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        if state.call("close_misreading", self.item["id"]):
            self.parent.raise_event("x-changed")
