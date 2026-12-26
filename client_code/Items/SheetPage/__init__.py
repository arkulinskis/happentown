import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import SheetPageTemplate
from ... import ht, router, state


class SheetPage(SheetPageTemplate):
    """One printed page for one address. item = a reply of street_letter. It names no recipient, says when the record was last
    updated and what it doesn't cover, and its QR code opens the same check."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.heading(self.title, 2)
        self.title.text = "Filed around %s" % it["address"]
        self.about.text = "Council papers in the record that name a place within %s of this address in %s, dated %s to %s." % (
            it["radius_text"], it["city_label"], ht.long_date(it["since"]), ht.long_date(it["printed"]))
        self.updated.text = ("The record for %s last took in a paper on %s. Papers published since then aren't here. Printed on %s." % (
            it["city_label"], ht.long_date(it["entered"]), ht.long_date(it["printed"])) if it["entered"]
            else "No real paper from %s is in the record yet. Printed on %s." % (it["city_label"], ht.long_date(it["printed"])))
        self.rows.items = it["items"]
        self.rows.visible = bool(it["items"])
        self.none.visible = not it["items"]
        self.none.text = ("Nothing found. No paper we read names a place in this circle. That is not a statement that the city decided nothing here."
                          if it["entered"] else "Nothing to show: this page only prints real papers, and there are none for this city yet.")
        more = it["total"] - len(it["items"])
        self.rest.text = "%s in this circle: open the address below." % state.plural(more, "more finding", "more findings") if more > 0 else ""
        self.rest.visible = more > 0
        self.missing.text = ". ".join(it["not_covered"]) + "." + ("" if it["exact"] else " The address was placed on its street, not on the exact building.")
        self.made.text = "Made with HappenTown from public council papers. The city didn't send it. The official paper decides; this is not legal advice."
        args = [it["city"], it["address"], it["radius"]] + ([it["lat"], it["lng"]] if it["exact"] else [])
        url = it["site"] + "/" + router.href("street", *args)
        self.where.text = it["site"].replace("https://", "") + "/#street"
        make = getattr(window, "qrcode", None)
        if make is not None:
            q = make(0, "M")
            q.addData(url)
            q.make()
            anvil.js.get_dom_node(self.qr).innerHTML = q.createSvgTag(3, 0)
