from anvil import *

from ._anvil_designer import SourceLineTemplate
from ... import router, state


class SourceLine(SourceLineTemplate):
    """Where a claim comes from. source = the server's evidence dict; expanded = True opens it (prints, single cases)."""

    def __init__(self, **properties):
        self._source, self._expanded, self._ready = None, False, False
        super().__init__(**properties)
        self._ready = True
        self._draw()

    def _draw(self):
        if not self._ready:
            return
        s: dict = self._source or {}
        state.set_attr(self.box, "hidden", None if s.get("sentence") else "")
        if not s.get("sentence"):
            return
        bits = [x for x in (s.get("body"), s.get("page_text"), state.short_date(s.get("published"))) if x]
        self.cite.text = "The paper says · " + ", ".join(bits)
        self.say.text = s["sentence"]
        self.dates.text, self.dates.visible = s.get("dates_text") or "", bool(s.get("dates_text"))
        state.set_attr(self.quote, "lang", s.get("lang") or "en")
        self.paper_link.visible = bool(s.get("paper_id"))
        if s.get("paper_id"):
            state.set_attr(self.paper_link, "href", router.href("paper", s["paper_id"]))
        self.official.visible = bool(s.get("url"))
        if s.get("url"):
            state.set_attr(self.official, "href", s["url"])
        state.set_attr(self.box, "open", "" if self._expanded else None)

    @property
    def source(self):
        return self._source

    @source.setter
    def source(self, value):
        self._source = value
        self._draw()

    @property
    def expanded(self):
        return self._expanded

    @expanded.setter
    def expanded(self, value):
        self._expanded = bool(value)
        self._draw()
