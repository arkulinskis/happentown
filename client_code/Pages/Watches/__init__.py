from anvil import *

from ._anvil_designer import WatchesTemplate
from ... import lifetime, state


class Watches(WatchesTemplate):
    """#watches (Operate): the person's watches as cards (edit, pause, map, delete), example watches to add."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.watches_panel.add_event_handler("x-changed", self._load)
        self.watches_panel.add_event_handler("x-edit", self._edit)
        self.samples_panel.add_event_handler("x-sample", self._sample)
        self.more_panel.add_event_handler("x-sample", self._sample)
        self.follows_panel.add_event_handler("x-changed", self._follows)
        self._load()
        self._follows()
        if args and args[0] == "new":
            self.new_button_click()

    def _load(self, **event_args):
        d = state.call("list_watches")
        if d is None:
            return
        ws = d["watches"]
        self.watches_panel.items = ws
        self.empty.visible = not ws
        names = set(w["name"] for w in ws)
        self.samples_panel.items = d["samples"] if not ws else []
        left = [s for s in d["samples"] if s["name"] not in names]
        self.more_panel.items = left if ws else []
        self.more.visible = bool(ws) and bool(left)
        self.limit.text = "%d of %d watches used." % (len(ws), d["max"]) if ws else ""
        self.d = d

    def _follows(self, **event_args):
        files = (state.call_quiet("list_follows") or {"files": []})["files"]
        self.follows_panel.items = files
        self.follow_part.visible = bool(files)

    def _sample(self, key, **event_args):
        r = state.call("add_sample_watch", key)
        if r:
            state.toast("Watch filed: %s. %s on your docket." % (r["watch"]["name"], state.plural(r["found"], "finding")), "ok")
            self._load()

    def _edit(self, watch, **event_args):
        from ...Dialogs.WatchEdit import WatchEdit
        r = alert(WatchEdit(watch=watch), buttons=[], role="app-dialog", large=True)
        if r:
            state.toast("Watch saved. %s reach it." % state.plural(r["found"], "finding"), "ok")
            self._load()

    @handle("new_button", "click")
    def new_button_click(self, **event_args):
        if len(self.d["watches"]) >= self.d["max"]:
            if self.d["max"] > self.d["free_max"] or lifetime.gate("Room for more than %d watches" % self.d["free_max"]):
                state.toast("You have all %d watches. Remove one first." % self.d["max"], "error")
            return
        from ...Dialogs.WatchEdit import WatchEdit
        r = alert(WatchEdit(), buttons=[], role="app-dialog", large=True)
        if r:
            state.toast("Watch filed. %s on your docket." % state.plural(r["found"], "finding"), "ok")
            self._load()
