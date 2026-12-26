from anvil import *

from ._anvil_designer import TrailStepTemplate
from ... import router, state


class TrailStep(TrailStepTemplate):
    """One paper in the life of a file. item = a step from Follow.trail; certain = same file number, otherwise "may be the same file"."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.when.text = state.short_date(it["date"])
        self.row.classes["is-here"] = it["here"]
        self.row.classes["is-maybe"] = not it["certain"]
        state.set_attr(self.link, "href", router.href("case", it["ref"]))
        if it["here"]:
            self.why.text = "This page"
        elif it["certain"]:
            self.why.text = it["why"] + (": \"%s\"" % it["number_line"] if it.get("number_line") else "")
        else:
            self.why.text = "May be the same file. " + it["why"] + ", without a shared file number."
