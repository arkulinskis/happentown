import json

import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import BlockTableTemplate


class BlockTable(BlockTableTemplate):
    """The city block on a walnut table (engine: theme/assets/hap-nd.js). It mounts when it is on screen; what was set before
    that is kept. Without WebGL the drawn block in the template stays. Pages put the same actions beside it as buttons."""

    def __init__(self, **properties):
        self._eng, self._data, self._day, self._key = None, None, "", ""
        super().__init__(**properties)

    def show(self, data):
        self._data = json.dumps(data)
        if self._eng is not None:
            self._eng.set(self._data)

    def set_day(self, iso):
        self._day = iso
        if self._eng is not None:
            self._eng.day(iso)

    def set_marker(self, key):
        self._key = key
        if self._eng is not None:
            self._eng.marker(key)

    def _open(self, ref):
        self.raise_event("open_case", ref=str(ref))

    def _moved(self, key):
        self.raise_event("moved", key=str(key))

    @handle("", "show")
    def form_show(self, **event_args):
        table = getattr(window, "HapTable", None)
        if self._eng is None and table is not None:
            self._eng = table.mount(anvil.js.get_dom_node(self.stage), self._open, self._moved)
            if self._data is not None:
                self._eng.set(self._data)
            if self._key:
                self._eng.marker(self._key)
            self._eng.day(self._day)

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._eng is not None:
            self._eng.destroy()
            self._eng = None
