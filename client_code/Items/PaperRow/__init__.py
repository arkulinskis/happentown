from anvil import *

from ._anvil_designer import PaperRowTemplate
from ... import ht, router, state


class PaperRow(PaperRowTemplate):
    """A council paper in the Record. item = a paper brief dict (title in its own language, English title, body...)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("paper", it["id"]))
        self.meta.text = " · ".join([it["body"], it["kind_label"], ht.long_date(it["published"]),
                                     "%s pages" % ht.thousands(it["pages"]), state.plural(it["findings"], "finding")])
