from anvil import *

from ._anvil_designer import StepRowTemplate
from ... import state


class StepRow(StepRowTemplate):
    """One step of a guide with the official page it comes from. item = {text, source, url}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.link.visible = bool(self.item["url"])
        if self.item["url"]:
            self.source.text = self.item["source"]
            state.set_attr(self.link, "href", self.item["url"])
