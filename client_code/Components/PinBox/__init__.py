from anvil import *

from ._anvil_designer import PinBoxTemplate


class PinBox(PinBoxTemplate):
    """Put the pin on the building: the map moves under a pin that stays in the middle, so it works with a finger, a mouse
    and the keyboard. The street list only knows one point per street; this gives the exact one."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.leaf.add_event_handler("picked", self._picked)

    def start(self, lat, lng, zoom=16):
        self.leaf.pick(lat, lng, zoom)

    def _picked(self, lat, lng, **event_args):
        self.raise_event("picked", lat=lat, lng=lng)
