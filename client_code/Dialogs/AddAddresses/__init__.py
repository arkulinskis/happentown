import anvil.server
from anvil import *

from ._anvil_designer import AddAddressesTemplate
from ... import ht, lifetime, state


class AddAddresses(AddAddressesTemplate):
    """Paste addresses for a client. Closes with the server's reply, or None."""

    def __init__(self, client_id="", **properties):
        super().__init__(**properties)
        self.client_id, self.city = client_id, "mtl"
        state.set_control_attr(self.lines_box, "aria-label", "Addresses, one per line")
        self._show()

    def _show(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        self.lines_box.placeholder = "4466 Rue Saint-Denis" if self.city == "mtl" else "Miera iela 41"

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        self._show()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        self._show()

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        r = anvil.server.call("add_places", self.client_id, self.city, self.lines_box.text or "")
        if not r.get("ok"):
            self.message.text, self.message.visible = r["error"], True
            if r.get("locked"):
                lifetime.gate("A longer address list for each client")
            return
        self.raise_event("x-close-alert", value=r)
