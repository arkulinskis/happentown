from anvil import *

from ._anvil_designer import ClientRowTemplate
from ... import router, state


class ClientRow(ClientRowTemplate):
    """One client in the list. item = a client from list_clients."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        state.set_attr(self.link, "href", router.href("clients", it["id"]))
        self.count.text = state.plural(it["count"], "address", "addresses") + (", %d not on the map yet" % it["unplaced"] if it["unplaced"] else "")
