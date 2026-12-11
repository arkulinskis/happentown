import json

import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import LeafMapTemplate


class LeafMap(LeafMapTemplate):
    """Wraps the map engine (theme/assets/ht-map.js). The engine mounts when the component is on screen; data set
    before that is kept and drawn once it is."""

    def __init__(self, **properties):
        self._height = "520px"
        self._data = None
        self._eng = None
        self._ready = False
        super().__init__(**properties)
        self._ready = True
        self._size()

    def _size(self):
        if self._ready:
            self.canvas.style["height"] = self._height

    @property
    def height(self):
        return self._height

    @height.setter
    def height(self, value):
        self._height = value or "520px"
        self._size()

    def show(self, data):
        self._data = json.dumps(data)
        if self._eng is not None:
            self._eng.set(self._data)

    def pin_count(self):
        return int(self._eng.pins()) if self._eng is not None else 0

    def _open(self, finding_id):
        self.raise_event("open_case", finding_id=str(finding_id))

    @handle("", "show")
    def form_show(self, **event_args):
        if self._eng is None:
            node = anvil.js.get_dom_node(self.canvas)
            self._eng = window.HTMap.mount(node, self._open)
            if self._data is not None:
                self._eng.set(self._data)

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._eng is not None:
            self._eng.destroy()
            self._eng = None
