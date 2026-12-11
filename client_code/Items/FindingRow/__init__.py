from anvil import *

from ._anvil_designer import FindingRowTemplate
from ... import router, state


class FindingRow(FindingRowTemplate):
    """A finding in a list (the Record, a paper's findings, nearby cases). item = a finding brief dict; optional
    'page' (shows p. N) and 'distance_text' (shows how far)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("case", it["id"]))
        bits = [it["ref"], it["city_label"], state.short_date(it["published"])]
        if it.get("page"):
            bits.append("p. %d" % it["page"])
        self.ref.text = " · ".join([b for b in bits if b])
        where = it["address"] or it["borough"]
        if it.get("distance_text"):
            where = "%s away · %s" % (it["distance_text"], where)
        self.where.text = where
        due = [x for x in (it.get("deadline_text") if (it.get("deadline_days") or -1) >= 0 else "",
                           it.get("hearing_text") if (it.get("hearing_days") or -1) >= 0 else "") if x]
        self.due.text = " · ".join(due)
        self.due.visible = bool(due)
