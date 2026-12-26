from anvil import *

from ._anvil_designer import PlaceBlockTemplate
from ... import ht, state


class PlaceBlock(PlaceBlockTemplate):
    """One address of a client with what the record holds around it. item = a place from get_client. Raises x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.heading(self.address, 2)
        n = len(it["items"])
        where = it["borough"] or it["city_label"]
        if not it["placed"]:
            self.line.text = "%s. This street isn't in our list, so nothing was checked. Put the pin on the building." % it["city_label"]
        else:
            self.line.text = "%s. %s%s" % (where, state.plural(n, "finding") if n else "Nothing in the record for this circle and period",
                                           "" if it["exact"] else ". Placed on its street, not on the exact building")
        self.pin_button.text = "Move the pin" if it["exact"] else "Put the pin on the building"
        state.set_control_attr(self.remove_button, "aria-label", "Remove " + it["address"])
        self.rows.items = it["items"]
        self.rows.visible = n > 0

    @handle("pin_button", "click")
    def pin_button_click(self, **event_args):
        from ...Dialogs.PinDialog import PinDialog
        lat, lng = (self.item["lat"], self.item["lng"]) if self.item["placed"] else ht.CENTRE[self.item["city"]]
        got = alert(PinDialog(address=self.item["address"], lat=lat, lng=lng, zoom=17 if self.item["placed"] else 13), buttons=[], role="app-dialog", large=True)
        if got and state.call("set_place_pin", self.item["id"], got[0], got[1]):
            self.parent.raise_event("x-changed")

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        if confirm("Remove %s from this client?" % self.item["address"], buttons=[("Remove", True), ("Keep it", False)]):
            if state.call("delete_place", self.item["id"]):
                self.parent.raise_event("x-changed")
