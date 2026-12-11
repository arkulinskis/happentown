from anvil import *

from ._anvil_designer import LandingTemplate
from ... import ht, state


class Landing(LandingTemplate):
    """#landing (Persuade): the promise, the exhibit (a page being read and stamped), how it works, the three verdicts,
    who it is for, the features and the FAQ. Static copy lives in the template; only the counter and the signed-in
    variations are set here."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        if me:
            state.set_attr(self.band_link, "href", "#watches")
        stats = state.call_quiet("get_stats")
        if stats and stats.get("pages"):
            self.pages_label.text = "%s pages read so far" % ht.thousands(stats["pages"])
