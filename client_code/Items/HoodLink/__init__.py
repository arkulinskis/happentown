from anvil import *

from ._anvil_designer import HoodLinkTemplate
from ... import router, state


class HoodLink(HoodLinkTemplate):
    """One borough in the list. item = {slug, name, count, city}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("hood", it["city"], it["slug"]))
        self.count.text = state.plural(it["count"], "finding") + " this week" if it["count"] else "quiet this week"
