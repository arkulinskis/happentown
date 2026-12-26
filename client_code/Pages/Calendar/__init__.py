from anvil import *

from ._anvil_designer import CalendarTemplate
from ... import ht, router, state


class Calendar(CalendarTemplate):
    """#calendar/<city>/<mine> (Operate): upcoming hearings and comment deadlines, each one a row with
    "Add to calendar" (.ics). Public; signed-in people can narrow it to their watches."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.city = args[0] if args and args[0] in ("mtl", "rix") else ""
        self.mine = len(args) > 1 and args[1] == "mine" and bool(state.me())
        self.whose.visible = bool(state.me())
        self.mine_part.visible = bool(state.me())
        if state.me():
            state.set_control_attr(self.url_box, "aria-label", "Your calendar address")
            state.set_control_attr(self.url_box, "readonly", "")
            self._feed((state.call_quiet("get_feed") or {}).get("url", ""))
        self._load()

    def _feed(self, url):
        self.url = url
        self.url_box.text = url
        self.url_part.visible = self.stop_button.visible = bool(url)
        self.feed_button.text = "Make a new address" if url else "Make a calendar address"

    def _load(self):
        ht.seg({"": self.c_all, "mtl": self.c_mtl, "rix": self.c_rix}, self.city,
               {"": "Both cities", "mtl": "Montréal", "rix": "Riga"})
        ht.seg({"all": self.w_all, "mine": self.w_mine}, "mine" if self.mine else "all",
               {"all": "Everything", "mine": "My watches"})
        d = state.call("get_hearings", self.city, self.mine, 120)
        if d is None:
            return
        events = [dict(e, _compact=False) for e in d["events"]]
        self.events_panel.items = events
        self.empty.visible = not events
        self.count.text = state.plural(len(events), "date") + " in the next four months" if events else ""
        if self.mine and not events:
            self.empty_text.text = "None of your watches has a hearing or deadline coming up."

    def _go(self):
        router.replace("calendar", self.city or "all", "mine" if self.mine else "all")
        self._load()

    @handle("c_all", "click")
    def c_all_click(self, **event_args):
        self.city = ""
        self._go()

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        self._go()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        self._go()

    @handle("w_all", "click")
    def w_all_click(self, **event_args):
        self.mine = False
        self._go()

    @handle("w_mine", "click")
    def w_mine_click(self, **event_args):
        self.mine = True
        self._go()

    @handle("file_button", "click")
    def file_button_click(self, **event_args):
        r = state.call("my_calendar_file")
        if r:
            ht.download_text(r["ics"], r["filename"], "text/calendar")
            state.toast("%s downloaded: open the file to add them." % state.plural(r["count"], "date"), "ok")

    @handle("feed_button", "click")
    def feed_button_click(self, **event_args):
        if self.url and not confirm("Make a new address? The old one stops working at once.", buttons=[("Make a new one", True), ("Keep this one", False)]):
            return
        r = state.call("make_feed")
        if r:
            self._feed(r["url"])
            state.toast("Paste the address into your calendar app, under add a calendar from an address.", "ok")

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        if state.call("stop_feed"):
            self._feed("")
            state.toast("The calendar address is closed.", "ok")

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        state.toast("Address copied." if ht.copy_text(self.url) else "Your browser blocked copying. Select the address and copy it by hand.", "ok")
