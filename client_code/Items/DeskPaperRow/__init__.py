from anvil import *

from ._anvil_designer import DeskPaperRowTemplate
from ... import ht, router, state


class DeskPaperRow(DeskPaperRowTemplate):
    """A paper on the clerk's desk list, with Remove (deletes the paper, its findings and their notices)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("paper", it["id"]))
        self.meta.text = " · ".join([it["city_label"], it["body"], ht.long_date(it["published"]),
                                     state.plural(it["findings"], "finding")])
        state.set_control_attr(self.remove_button, "aria-label", "Remove %s" % it["title"])

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        if not confirm("Remove this paper and its %s from the record? Notices about them disappear from dockets."
                       % state.plural(self.item["findings"], "finding"),
                       buttons=[("Remove", True), ("Keep it", False)]):
            return
        if state.call("delete_paper", self.item["id"]) is not None:
            state.toast("Paper removed.", "ok")
            self.parent.raise_event("x-removed")
