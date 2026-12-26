from anvil import *

from ._anvil_designer import CorrectionsTemplate
from ... import state


class Corrections(CorrectionsTemplate):
    """#corrections (public): every correction, newest first (Misreadings.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = state.call("get_corrections")
        self.rows.items = d["items"]
        self.empty.visible = not d["items"]
