import anvil.server
from anvil import *

from ._anvil_designer import WatchEditTemplate
from ... import ht, state
from ...Components.PinBox import PinBox


class WatchEdit(WatchEditTemplate):
    """File or edit a watch. Find places the typed address with the street gazetteer; picking a role fills in its usual
    topics. Closes with the server's reply {watch, found}, or None."""

    def __init__(self, watch=None, **properties):
        super().__init__(**properties)
        m = ht.meta()
        self.w = watch or {}
        self.city = self.w.get("city") or "mtl"
        self.place = None
        if self.w:
            self.heading.text = "Edit the watch"
            self.save_button.text = "Save the watch"
            self.place = {"lat": self.w["lat"], "lng": self.w["lng"], "borough": self.w.get("borough", ""),
                          "name": self.w["address"]}
            self.found.text = "Placed in %s" % (self.w.get("borough") or ht.city_label(self.city))
        self.name_box.text = self.w.get("name", "")
        self.address_box.text = self.w.get("address", "")
        self.radius_box.items = [(("%d m" % r) if r < 1000 else ("%g km" % (r / 1000.0)), r) for r in m["radii"]]
        self.radius_box.selected_value = self.w.get("radius", 300)
        self.roles = {r["key"]: r for r in m["roles"]}
        self.role_box.items = [(r["label"], r["key"]) for r in m["roles"]]
        self.role_box.selected_value = self.w.get("role", "restaurant")
        state.set_control_attr(self.radius_box, "aria-label", "Circle around it")
        state.set_control_attr(self.role_box, "aria-label", "Who you are")
        state.set_control_attr(self.address_box, "autocomplete", "street-address")
        chosen = self.w.get("topics") or self.roles[self.role_box.selected_value]["topics"]
        self.topics_panel.items = [{"key": t["key"], "label": t["label"], "on": t["key"] in chosen} for t in m["topics"]]
        self.pin = None
        self._show_city()

    @handle("pin_button", "click")
    def pin_button_click(self, **event_args):
        """The street list knows one point per street: this sets the exact one, also for a street it doesn't know."""
        self._say("")
        if len((self.address_box.text or "").strip()) < 3:
            self._say("Type the address first.")
            return
        if self.place is None:
            r = anvil.server.call("locate", self.city, self.address_box.text or "")
            self.place = r["place"] if r.get("ok") else None
        lat, lng = (self.place["lat"], self.place["lng"]) if self.place else ht.CENTRE[self.city]
        if self.pin is None:
            self.pin = PinBox()
            self.pin.add_event_handler("picked", self._picked)
            self.pin_slot.add_component(self.pin)
        self.pin.start(lat, lng, 17 if self.place else 13)

    def _no_pin(self):
        self.pin_slot.clear()
        self.pin = None

    def _picked(self, lat, lng, **event_args):
        self.place = {"lat": lat, "lng": lng, "borough": (self.place or {}).get("borough", ""), "name": self.address_box.text or ""}
        self.found.text = "The pin sets the exact spot."

    def _show_city(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        self.address_box.placeholder = "4520 Rue Saint-Denis" if self.city == "mtl" else "Miera iela 15"
        self.name_box.placeholder = "Bistro on Saint-Denis" if self.city == "mtl" else "Café on Miera iela"

    def _say(self, text):
        self.message.text, self.message.visible = text, bool(text)

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        if self.city != "mtl":
            self.city, self.place = "mtl", None
            self._no_pin()
            self.found.text = ""
        self._show_city()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        if self.city != "rix":
            self.city, self.place = "rix", None
            self._no_pin()
            self.found.text = ""
        self._show_city()

    @handle("role_box", "change")
    def role_box_change(self, **event_args):
        want = self.roles[self.role_box.selected_value]["topics"]
        self.topics_panel.items = [dict(t, on=t["key"] in want) for t in self.topics_panel.items]

    @handle("address_box", "change")
    def address_box_change(self, **event_args):
        self.place = None
        self.found.text = ""

    @handle("address_box", "pressed_enter")
    def address_box_pressed_enter(self, **event_args):
        self.find_button_click()

    @handle("find_button", "click")
    def find_button_click(self, **event_args):
        self._say("")
        r = anvil.server.call("locate", self.city, self.address_box.text or "")
        if not r.get("ok"):
            self.place = None
            self.found.text = ""
            self._say("%s Or put the pin on the building." % r.get("error"))
            return
        self.place = r["place"]
        if self.pin is not None:
            self.pin.start(self.place["lat"], self.place["lng"], 17)
        self.found.text = "Found: %s, %s" % (self.place["name"], self.place["borough"] or ht.city_label(self.city))

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._say("")
        if self.place is None:
            self.find_button_click()
            if self.place is None:
                return
        data = {"city": self.city, "name": self.name_box.text or "", "address": self.address_box.text or "",
                "lat": self.place["lat"], "lng": self.place["lng"], "borough": self.place.get("borough", ""),
                "radius": self.radius_box.selected_value, "role": self.role_box.selected_value,
                "topics": [t["key"] for t in self.topics_panel.items if t["on"]]}
        self.save_button.enabled = False
        try:
            r = anvil.server.call("save_watch", data, self.w.get("id"))
        finally:
            self.save_button.enabled = True
        if not r.get("ok"):
            self._say(r.get("error"))
            return
        self.raise_event("x-close-alert", value=r)
