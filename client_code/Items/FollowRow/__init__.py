from anvil import *

from ._anvil_designer import FollowRowTemplate
from ... import router, state


class FollowRow(FollowRowTemplate):
    """A file someone follows. item = {ref, title, where, outcome, new, gone, demo}. Raises x-changed on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", None if it["gone"] else router.href("case", it["ref"]))
        new = "%s new in this file. " % state.plural(it["new"], "paper is", "papers are") if it["new"] else ""
        self.line.text = "%s%s%s" % ("Fictional example. " if it["demo"] else "", new, it["outcome"])
        self.seen_button.visible = bool(it["new"])
        self.stop_button.visible = not it["new"]
        state.set_control_attr(self.seen_button, "aria-label", "Seen: " + it["title"])
        state.set_control_attr(self.stop_button, "aria-label", "Stop following: " + it["title"])

    @handle("seen_button", "click")
    def seen_button_click(self, **event_args):
        if state.call("see_follow", self.item["ref"]):
            self.parent.raise_event("x-changed")

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        if state.call("unfollow", self.item["ref"]):
            state.toast("You no longer follow this file.", "ok")
            self.parent.raise_event("x-changed")
