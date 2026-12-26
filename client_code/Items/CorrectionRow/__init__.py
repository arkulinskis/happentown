from anvil import *

from ._anvil_designer import CorrectionRowTemplate
from ... import ht, router, state


class CorrectionRow(CorrectionRowTemplate):
    """One public correction: date, field, old and new wording. When a private name was taken out, the old wording is not kept."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.meta.text = " · ".join([x for x in ("Fictional example" if it["demo"] else "", ht.long_date(it["date"]), it["ref"], it["field"]) if x])
        state.set_attr(self.link, "href", router.href("case", it["ref"]))
        self.old.text = "Taken out: it named a private person." if it["hidden"] else (it["old"] or "(empty)")
        self.new.text = it["new"] or "(empty)"
