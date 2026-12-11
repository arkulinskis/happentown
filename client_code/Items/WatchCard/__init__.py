from anvil import *

from ._anvil_designer import WatchCardTemplate
from ... import router, state


class WatchCard(WatchCardTemplate):
    """One watch. item = a watch dict from list_watches. Edit raises x-edit(watch); pause and delete change it on the
    server and raise x-changed so the page reloads."""

    def __init__(self, **properties):
        super().__init__(**properties)
        w = self.item
        self.who.text = "%s · %s" % (w["city_label"], w["role_label"])
        self.address.text = w["address"] + (" (%s)" % w["borough"] if w["borough"] else "")
        c = w["counts"]
        self.c_affects.text = "%d affect you" % c.get("affects", 0) if c.get("affects", 0) != 1 else "1 affects you"
        self.c_look.text = "%d worth a look" % c.get("look", 0)
        self.c_record.text = "%d for the record" % c.get("record", 0)
        self.paused.visible = not w["active"]
        self.card.classes["paused"] = not w["active"]
        self.pause_button.text = "Pause" if w["active"] else "Resume"
        self.partner_box.visible = bool(w["partner"])
        self.partner.text = w["partner"]
        state.set_attr(self.partner_link, "href", w["partner_url"] or None)
        state.set_attr(self.map_link, "href", router.href("map", w["city"]))
        state.set_attr(self.delete_button, "aria-label", "Delete the watch " + w["name"])
        state.set_control_attr(self.delete_button, "aria-label", "Delete the watch " + w["name"])

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        self.parent.raise_event("x-edit", watch=self.item)

    @handle("pause_button", "click")
    def pause_button_click(self, **event_args):
        if state.call("set_watch_active", self.item["id"], not self.item["active"]) is not None:
            state.toast("Watch resumed." if not self.item["active"] else "Watch paused: it stays here, quiet.", "ok")
            self.parent.raise_event("x-changed")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Its notices leave your docket too. The record itself doesn't change.",
                   title="Delete the watch \"%s\"?" % self.item["name"],
                   buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            if state.call("delete_watch", self.item["id"]) is not None:
                state.toast("Watch deleted.", "ok")
                self.parent.raise_event("x-changed")
