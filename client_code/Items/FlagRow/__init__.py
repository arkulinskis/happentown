from anvil import *

from ._anvil_designer import FlagRowTemplate
from ... import router, state


class FlagRow(FlagRowTemplate):
    """One paper flag of the table model as an ordinary link. item = {id, title, filed, status_label}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("case", it["id"]))
        self.when.text = state.short_date(it["filed"])
        self.title.text = "%s (%s)" % (it["title"], it["status_label"].lower())
