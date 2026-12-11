from anvil import *

from ._anvil_designer import DraftRowTemplate


class DraftRow(DraftRowTemplate):
    """One draft finding at the clerk's desk: Keep tick, editable title and summary (written back into the item),
    the sentence it highlights, where it was placed and its dates."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.where.text = it["address"] if it.get("located") else "%s (not placed on the map)" % (it["address"] or "No street found")
        bits = []
        if it.get("deadline"):
            bits.append("Comments close %s" % it["deadline"])
        if it.get("hearing"):
            bits.append("Hearing %s" % it["hearing"])
        self.dates.text = " · ".join(bits)
        self.dates.visible = bool(bits)
        self._look()

    def _look(self):
        self.box.classes["is-dropped"] = not self.item.get("keep")

    @handle("keep", "change")
    def keep_change(self, **event_args):
        self._look()
