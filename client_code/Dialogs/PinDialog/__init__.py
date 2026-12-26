from anvil import *

from ._anvil_designer import PinDialogTemplate


class PinDialog(PinDialogTemplate):
    """Choose the exact point of an address. Closes with (lat, lng), or None."""

    def __init__(self, address="", lat=0, lng=0, zoom=16, **properties):
        super().__init__(**properties)
        self.address.text = address
        self.spot = (lat, lng)
        self.pin.add_event_handler("picked", self._picked)
        self.pin.start(lat, lng, zoom)

    def _picked(self, lat, lng, **event_args):
        self.spot = (lat, lng)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=self.spot)
