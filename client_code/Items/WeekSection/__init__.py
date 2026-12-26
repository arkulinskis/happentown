from anvil import *

from ._anvil_designer import WeekSectionTemplate
from ... import state


class WeekSection(WeekSectionTemplate):
    """One topic of the weekly view. item = {label, items}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.heading(self.label, 2)
        n = len(self.item["items"])
        self.label.text = "%s, %d" % (self.item["label"], n) if n else self.item["label"]
        self.rows.items = self.item["items"]
        self.rows.visible = n > 0
        self.none.visible = n == 0
