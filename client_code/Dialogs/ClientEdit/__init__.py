import anvil.server
from anvil import *

from ._anvil_designer import ClientEditTemplate
from ... import ht, lifetime


class ClientEdit(ClientEditTemplate):
    """Add or change a client. Closes with the saved client, or None."""

    def __init__(self, client=None, **properties):
        super().__init__(**properties)
        c = self.c = client or {}
        if c:
            self.heading.text = "Edit the client"
        self.name_box.text, self.note_box.text = c.get("name", ""), c.get("note", "")
        self.radius_box.items = [(("%d m" % r) if r < 1000 else ("%g km" % (r / 1000.0)), r) for r in ht.meta()["radii"]]
        self.radius_box.selected_value = c.get("radius", 300)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = anvil.server.call("save_client", self.name_box.text or "", self.note_box.text or "", self.radius_box.selected_value, self.c.get("id"))
        if not r.get("ok"):
            self.message.text, self.message.visible = r["error"], True
            if r.get("locked"):
                lifetime.gate("A longer client list")
            return
        self.raise_event("x-close-alert", value=r["client"])
