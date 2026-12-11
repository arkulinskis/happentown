from anvil import *

from ._anvil_designer import TopicChipTemplate


class TopicChip(TopicChipTemplate):
    """A topic to follow, as a tick-box chip. item = {key, label, on}; the tick writes back to item['on']."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.box.classes["on"] = bool(self.item["on"])

    @handle("check", "change")
    def check_change(self, **event_args):
        self.box.classes["on"] = bool(self.check.checked)
