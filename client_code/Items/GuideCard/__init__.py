from anvil import *

from ._anvil_designer import GuideCardTemplate
from ... import ht, state


class GuideCard(GuideCardTemplate):
    """How to object or support one kind of file. item = a guide from HowTo.guide."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.heading(self.title, 2)
        self.steps.items = self.item["steps"]
        self.checked.text = "Official pages read on %s. %s This is information, not legal advice." % (ht.long_date(self.item["checked"]), self.item["lang_note"])
