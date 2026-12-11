from anvil import *

from ._anvil_designer import StampTemplate

LABELS = {"affects": "Affects you", "look": "Worth a look", "record": "For the record"}


class Stamp(StampTemplate):
    """The verdict stamp on a notice or case: level = affects | look | record (sets the ink), text = the words."""

    def __init__(self, **properties):
        self._level, self._text, self._ready = "affects", "", False
        super().__init__(**properties)
        self._ready = True
        self._draw()

    def _draw(self):
        if not self._ready:
            return
        for k in LABELS:
            self.box.classes["lv-" + k] = k == self._level
        self.words.text = self._text or LABELS.get(self._level, "")

    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, value):
        self._level = value if value in LABELS else "record"
        self._draw()

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        self._text = value or ""
        self._draw()
