from anvil import *

from ._anvil_designer import RecordTemplate
from ... import ht, router, state


class Record(RecordTemplate):
    """#record/<city>/<tab> (Operate): search every finding or paper by words, city and topic. Public."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.city = args[0] if args and args[0] in ("mtl", "rix") else ""
        self.tab = args[1] if len(args) > 1 and args[1] in ("findings", "papers") else "findings"
        self.limit = 30
        m = ht.meta()
        self.topic_box.items = [("Every topic", "")] + [(t["label"], t["key"]) for t in m["topics"]]
        state.set_control_attr(self.topic_box, "aria-label", "Topic")
        state.set_control_attr(self.query_box, "aria-label", "Search the record")
        self._load()

    def _load(self):
        ht.seg({"": self.c_all, "mtl": self.c_mtl, "rix": self.c_rix}, self.city,
               {"": "Both cities", "mtl": "Montréal", "rix": "Riga"})
        for key, btn in (("findings", self.t_findings), ("papers", self.t_papers)):
            btn.role = ["tab", "on"] if key == self.tab else ["tab"]
            state.set_control_attr(btn, "aria-pressed", "true" if key == self.tab else "false")
        self.topic_box.visible = self.tab == "findings"
        d = state.call("get_record", self.city, self.query_box.text or "", self.topic_box.selected_value or "",
                       self.tab, self.limit)
        if d is None:
            return
        rows = d["findings"] if self.tab == "findings" else d["papers"]
        self.findings_panel.items = d["findings"]
        self.papers_panel.items = d["papers"]
        self.findings_panel.visible = self.tab == "findings"
        self.papers_panel.visible = self.tab == "papers"
        self.empty.visible = not rows
        word = "finding" if self.tab == "findings" else "paper"
        self.count.text = ("Showing %d of %s" % (len(rows), state.plural(d["total"], word))) if rows else ""
        self.more_button.visible = len(rows) < d["total"]

    def _where(self):
        router.replace("record", self.city or "all", self.tab)

    def _reset(self):
        self.limit = 30
        self._where()
        self._load()

    @handle("c_all", "click")
    def c_all_click(self, **event_args):
        self.city = ""
        self._reset()

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        self._reset()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        self._reset()

    @handle("t_findings", "click")
    def t_findings_click(self, **event_args):
        self.tab = "findings"
        self._reset()

    @handle("t_papers", "click")
    def t_papers_click(self, **event_args):
        self.tab = "papers"
        self._reset()

    @handle("topic_box", "change")
    def topic_box_change(self, **event_args):
        self._reset()

    @handle("query_box", "pressed_enter")
    def query_box_pressed_enter(self, **event_args):
        self._reset()

    @handle("search_button", "click")
    def search_button_click(self, **event_args):
        self._reset()

    @handle("more_button", "click")
    def more_button_click(self, **event_args):
        self.limit += 30
        self._load()
