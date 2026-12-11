from anvil import *

from ._anvil_designer import FactRowTemplate


class FactRow(FactRowTemplate):
    """One exhibit on a case: {label, value} (seats, storeys, hours, file number...)."""

    def __init__(self, **properties):
        super().__init__(**properties)
