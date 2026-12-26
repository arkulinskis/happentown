from anvil import *

from ._anvil_designer import EvidenceRowTemplate
from ... import ht, router, state


class EvidenceRow(EvidenceRowTemplate):
    """One finding with its sentence open, for pages that are read or printed as a whole (street page, borough page, weekly view,
    client report). item = a finding brief, optionally with distance_text. Links use the reference, which survives a demo reload."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("case", it["ref"]))
        self.meta.text = " · ".join([x for x in ("Fictional example" if it["demo"] else "", it.get("distance_text"), it["address"] or it["borough"],
                                                 it["topic_label"], it["status_label"]) if x])
        due = []
        if it["deadline"]:
            due.append("%s (%s)" % (it["deadline_text"], ht.long_date(it["deadline"])))
        if it["hearing"]:
            due.append("%s (%s)" % ("Hearing" if (it["hearing_days"] or 0) >= 0 else "Heard", ht.long_date(it["hearing"])))
        self.due.text = " · ".join(due)
        self.due.visible = bool(due)
