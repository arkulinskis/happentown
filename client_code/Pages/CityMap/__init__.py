from anvil import *

from ._anvil_designer import CityMapTemplate
from ... import ht, router, state


class CityMap(CityMapTemplate):
    """#map/<city> (Operate): every finding in Montréal or Riga as a pin, coloured by its verdict for the signed-in
    person; their watches as circles. Opening a pin goes to the case."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.city = args[0] if args and args[0] in ("mtl", "rix") else "mtl"
        self.leaf.add_event_handler("open_case", self._open)
        self.guest_note.visible = not state.me()
        self._load()

    def _load(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        d = state.call("get_map", self.city)
        if d is None:
            return
        self.leaf.show(d)
        mine = len([p for p in d["pins"] if p["level"]])
        self.sub.text = "%s in %s%s." % (state.plural(len(d["pins"]), "finding"), ht.city_label(self.city),
                                         (", %d reaching your watches" % mine) if d["signed_in"] and d["watches"] else "")

    def _open(self, finding_id, **event_args):
        router.go("case", finding_id)

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        router.replace("map", "mtl")
        self._load()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        router.replace("map", "rix")
        self._load()
