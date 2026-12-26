import anvil.js
import anvil.server
from anvil import *

from ._anvil_designer import StreetPageTemplate
from ... import ht, lifetime, router, state


class StreetPage(StreetPageTemplate):
    """#street/<city>/<address>/<radius>/<lat>/<lng> (Operate, public): one printed page for an address, from real papers only.
    The QR code on the page opens this same address. Many addresses at once are part of the one-time unlock."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        args = list(args) + [""] * 5
        self.city = args[0] if args[0] in ("mtl", "rix") else "mtl"
        self.spot = (args[3], args[4]) if args[3] and args[4] else None
        self.address_box.text = args[1]
        self.radius_box.items = [(("Within %d m" % r) if r < 1000 else ("Within %g km" % (r / 1000.0)), r) for r in ht.meta()["radii"]]
        self.radius_box.selected_value = int(args[2]) if args[2].isdigit() and int(args[2]) in ht.meta()["radii"] else 500
        state.set_control_attr(self.address_box, "aria-label", "Address")
        state.set_control_attr(self.radius_box, "aria-label", "How far around it")
        self.many_button.visible = bool(state.me())
        self._city()
        self._sheets([])
        if args[1]:
            self._make()

    def _city(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        self.address_box.placeholder = "4520 Rue Saint-Denis" if self.city == "mtl" else "Miera iela 15"

    def _say(self, text):
        self.message.text, self.message.visible = text, bool(text)

    def _sheets(self, pages):
        self.sheets.items = pages
        self.print_button.visible = bool(pages)
        self.copy_button.visible = len(pages) == 1

    def _make(self):
        self._say("")
        lat, lng = self.spot or (None, None)
        r = anvil.server.call("street_letter", self.city, self.address_box.text or "", lat, lng, self.radius_box.selected_value)
        if not r.get("ok"):
            self._sheets([])
            self._say(r["error"])
            return
        self._sheets([r])
        router.replace("street", self.city, r["address"], r["radius"], *([r["lat"], r["lng"]] if r["exact"] else []))

    def _switch(self, city):
        if city != self.city:
            self.city, self.spot = city, None
            self._city()

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self._switch("mtl")

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self._switch("rix")

    @handle("address_box", "change")
    def address_box_change(self, **event_args):
        self.spot = None

    @handle("address_box", "pressed_enter")
    def address_box_pressed_enter(self, **event_args):
        self._make()

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        self._make()

    @handle("radius_box", "change")
    def radius_box_change(self, **event_args):
        if self.copy_button.visible:
            self._make()

    @handle("pin_button", "click")
    def pin_button_click(self, **event_args):
        from ...Dialogs.PinDialog import PinDialog
        address = (self.address_box.text or "").strip()
        if len(address) < 3:
            self._say("Type the address first, so the page can name it.")
            return
        if self.spot:
            lat, lng, zoom = float(self.spot[0]), float(self.spot[1]), 17
        else:
            r = state.call("find_address", self.city, address)
            if not r:
                return
            lat, lng, zoom = r["center"][0], r["center"][1], 17 if r["known"] else 13
        got = alert(PinDialog(address=address, lat=lat, lng=lng, zoom=zoom), buttons=[], role="app-dialog", large=True)
        if got:
            self.spot = got
            self._make()

    @handle("many_button", "click")
    def many_button_click(self, **event_args):
        if not lifetime.gate("Street pages for many addresses at once"):
            return
        from ...Dialogs.ManyAddresses import ManyAddresses
        text = alert(ManyAddresses(), buttons=[], role="app-dialog", large=True)
        if text:
            r = state.call("street_letters", self.city, text, self.radius_box.selected_value)
            if r:
                self._sheets(r["pages"])
                self._say("%s ready to print.%s" % (state.plural(len(r["pages"]), "page"), " I don't know the street of: %s. Make those one by one with the pin."
                                                    % "; ".join(r["unknown"]) if r["unknown"] else ""))

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        ht.print_page()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        url = anvil.js.window.location.href
        state.toast("Link copied." if ht.copy_text(url) else url, "ok")
