from anvil import *

from ._anvil_designer import StepsTemplate
from ... import ht, router, state


class Steps(StepsTemplate):
    """#steps/<city>/<kind> (public): how to object to or support a file, with the official source of every step (HowTo.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        args = list(args) + ["", ""]
        self.city, self.kind = args[0] if args[0] in ("mtl", "rix") else "mtl", args[1]
        self.all = state.call("get_steps")["guides"]
        self._show()

    def _show(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        mine = [g for g in self.all if g["city"] == self.city]
        one = [g for g in mine if g["kind"] == self.kind]
        self.guides.items = one or mine
        self.all_link.visible = bool(one)
        state.set_attr(self.all_link, "href", router.href("steps", self.city))

    def _go(self, city):
        self.city, self.kind = city, ""
        router.replace("steps", city)
        self._show()

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self._go("mtl")

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self._go("rix")
