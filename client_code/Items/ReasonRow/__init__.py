from anvil import *

from ._anvil_designer import ReasonRowTemplate


class ReasonRow(ReasonRowTemplate):
    """One reason a case reaches a watch ("120 m from 4520 Rue Saint-Denis", "You follow terraces"). item = {text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
