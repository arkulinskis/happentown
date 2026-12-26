from anvil import *
from anvil.js import window

from ._anvil_designer import HoodTemplate
from ... import ht, router, state


class Hood(HoodTemplate):
    """#hood and #hood/<city>/<borough>/<last day>/examples (public): seven days of one borough, made from the record when opened.
    Real papers only; the fictional examples have their own labelled view. The shared address is /week/..., which has a link preview."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        args = list(args) + [""] * 4
        self.list_part.visible = not args[1]
        self.page_part.visible = bool(args[1])
        if not args[1]:
            cities = {c["key"]: c["hoods"] for c in state.call("list_hoods")["cities"]}
            self.mtl_panel.items, self.rix_panel.items = cities["mtl"], cities["rix"]
            return
        ex = args[3] == "examples"
        d = state.call("get_hood", args[0], args[1], args[2], ex)
        if d is None:
            router.go("hood")
            return
        self.d = d
        window.document.title = "%s, week to %s · HappenTown" % (d["name"], ht.long_date(d["end"]))
        self.title.text = ("Fictional examples: " if ex else "") + d["name"]
        seen = ("The record for %s last took in a paper on %s." % (d["city_label"], ht.long_date(d["entered"]))) if d["entered"] else \
            "No real paper from %s is in the record yet." % d["city_label"]
        self.sub.text = "%s to %s. %s" % (ht.long_date(d["start"]), ht.long_date(d["end"]),
                                          "These papers don't exist. They show what the page looks like." if ex else seen)
        self.rows.items = d["items"]
        self.rows.visible = bool(d["items"])
        self.empty.visible = not d["items"]
        self.empty_text.text = "That only means no paper we read names a place in %s. It doesn't mean the city decided nothing." % d["name"]
        tail = ["examples"] if ex else []
        state.set_attr(self.prev_link, "href", router.href("hood", d["city"], d["slug"], d["prev"], *tail))
        self.next_link.visible = bool(d["next"])
        state.set_attr(self.next_link, "href", router.href("hood", d["city"], d["slug"], d["next"], *tail))
        self.example_link.visible = d["has_examples"]
        self.example_text.text = "Back to the real papers" if ex else "Show fictional examples"
        state.set_attr(self.example_link, "href", router.href("hood", d["city"], d["slug"], d["end"], *([] if ex else ["examples"])))
        self.share_button.visible = not ex

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        state.toast("Link copied." if ht.copy_text(self.d["share"]) else self.d["share"], "ok")

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        ht.print_page()
