from anvil import *

from ._anvil_designer import PaperTemplate
from ... import ht, state


class Paper(PaperTemplate):
    """#paper/<id> (Operate): one council paper: who published it, its findings in page order and its text."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        r = state.call_quiet("get_paper", args[0]) if args else None
        ok = bool(r and r.get("ok"))
        self.missing.visible = not ok
        self.grid.visible = ok
        self.source_link.visible = False
        if not ok:
            self.title.text = "Paper not found"
            self.demo.visible = False
            self.title_en.visible = False
            return
        p = r["paper"]
        self.crumb.text = p["kind_label"]
        self.body.text = "%s · %s" % (p["body"], p["city_label"])
        self.title.text = p["title"]
        self.title_en.text = p["title_en"]
        self.title_en.visible = bool(p["title_en"] and p["title_en"] != p["title"])
        state.set_attr(self.title, "lang", p["lang"] or "en")
        self.facts.text = " · ".join([p["kind_label"], ht.long_date(p["published"]),
                                      "%s pages" % ht.thousands(p["pages"])])
        self.demo.visible = p["demo"]
        if p["source_url"]:
            self.source_link.visible = True
            state.set_attr(self.source_link, "href", p["source_url"])
        self.findings_panel.items = r["findings"]
        self.found.text = ("%s, in page order." % state.plural(len(r["findings"]), "finding")) if r["findings"] \
            else "Nothing in this paper reaches a street or a topic the reader follows."
        self.text.text = p["text_preview"] + ("\n\n[...]" if p["text_more"] else "")
        state.set_attr(self.text, "lang", p["lang"] or "en")
        self.chars.text = "Excerpt" if p["text_more"] else ""
