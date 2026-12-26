from anvil import *

from ._anvil_designer import NoticeCardTemplate
from ... import router, state


class NoticeCard(NoticeCardTemplate):
    """One filing on the docket. item = a notice dict from get_docket (finding fields + level, read, saved, watch_name).
    Save toggles the bookmark; changes raise x-changed on the panel so the page recounts."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("case", it["finding_id"]))
        self.ref.text = "%s, %s" % (it["ref"], state.short_date(it["published"]))
        where = it["address"] or it["borough"]
        if it.get("distance_text") and it.get("watch_name"):
            where += " · %s from %s" % (it["distance_text"], it["watch_name"])
        self.where.text = " · ".join([x for x in ("Fictional example" if it["demo"] else "", it["topic_label"], where) if x])
        self.dot.visible = not it["read"]
        self.card.classes["unread"] = not it["read"]
        for k in ("affects", "look", "record"):
            self.card.classes["lv-" + k] = it["level"] == k
        state.set_attr(self.save_button, "data-key", "save-" + it["notice_id"])
        self._show_saved()

    def _show_saved(self):
        on = bool(self.item["saved"])
        self.save_button.text = "Saved" if on else "Save"
        self.save_button.role = ["btn", "btn-sm", "btn-ghost", "ic-bookmark", "save-btn"] + (["on"] if on else [])
        state.set_control_attr(self.save_button, "aria-pressed", "true" if on else "false")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = state.call("set_saved", self.item["notice_id"], not self.item["saved"])
        if r is not None:
            self.item["saved"] = r["saved"]
            self._show_saved()
            if self.parent is not None:
                self.parent.raise_event("x-changed")
