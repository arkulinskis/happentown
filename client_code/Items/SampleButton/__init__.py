from anvil import *

from ._anvil_designer import SampleButtonTemplate


class SampleButton(SampleButtonTemplate):
    """One example watch ('A restaurant on Rue Saint-Denis'). item = {key, label, city_label}; raises x-sample(key)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.button.text = "%s, %s" % (self.item["label"], self.item["city_label"])

    @handle("button", "click")
    def button_click(self, **event_args):
        self.parent.raise_event("x-sample", key=self.item["key"])
