from anvil import *

from ._anvil_designer import ExhibitTemplate


class Exhibit(ExhibitTemplate):
    """The landing hero's object (static HTML; the motion is CSS in app.css under "exhibit")."""

    def __init__(self, **properties):
        super().__init__(**properties)
