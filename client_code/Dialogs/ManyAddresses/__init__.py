from anvil import *

from ._anvil_designer import ManyAddressesTemplate
from ... import state


class ManyAddresses(ManyAddressesTemplate):
    """Paste addresses, one per line. Closes with the text, or None."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_control_attr(self.lines_box, "aria-label", "Addresses, one per line")

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=self.lines_box.text or None)
