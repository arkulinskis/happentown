from anvil import *

from ._anvil_designer import HomeTemplate
from ... import ht, router, state

LABELS = {"all": "All", "affects": "Affects you", "look": "Worth a look", "record": "For the record",
          "unread": "Unread", "saved": "Saved"}
EMPTY = {"affects": "Nothing inside your circles on your topics right now. That is good news.",
         "look": "Nothing close by on other topics.", "record": "Nothing further out on your topics.",
         "unread": "You have read everything. The clerk is impressed.", "saved": "Save a finding with its bookmark button to keep it here.",
         "all": ""}


class Home(HomeTemplate):
    """#home = the docket (Operate): every notice that reaches the person's watches, filtered by verdict, unread or saved;
    the next hearings and deadlines; this week's pages. New people see example watches to start from."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.which = args[0] if args and args[0] in LABELS else "all"
        self.buttons = {"all": self.f_all, "affects": self.f_affects, "look": self.f_look, "record": self.f_record,
                        "unread": self.f_unread, "saved": self.f_saved}
        for key, btn in self.buttons.items():
            btn.tag.key = key
            btn.add_event_handler("click", self._filter_click)
        self.notices_panel.add_event_handler("x-changed", self._changed)
        self.samples_panel.add_event_handler("x-sample", self._sample)
        self.news_panel.add_event_handler("x-changed", self._load)
        self._load()

    def _load(self, **event_args):
        d = state.call("get_docket", self.which)
        if d is None:
            return
        self.d = d
        me = state.me() or {}
        first = (me.get("name") or "").split(" ")[0]
        c = d["counts"]
        if d["watches"]:
            self.sub.text = "Court is in session%s. %s, %s unread, across %s." % (
                ", " + first if first else "", state.plural(c["all"], "filing"), c["unread"],
                state.plural(d["active_watches"], "active watch", "active watches"))
        else:
            self.sub.text = "Court is in session%s. File a watch and the reader will tell you what reaches it." % (
                ", " + first if first else "")
        ht.seg(self.buttons, self.which, LABELS, c)
        self.notices_panel.items = d["items"]
        self.news_panel.items = d["news"]
        self.news_part.visible = bool(d["news"])
        self.no_watches.visible = not d["watches"]
        self.no_match.visible = bool(d["watches"]) and not d["items"]
        self.no_match_text.text = EMPTY.get(self.which, "") or "Your watches don't reach anything on the record yet."
        self.read_all_button.visible = c["unread"] > 0
        if not d["watches"]:
            self.samples_panel.items = state.call("list_watches")["samples"]
        self.soon_panel.items = d["soon"]
        self.no_soon.visible = not d["soon"]
        self.week_label.text = ("The reader went through %s pages in %s this week, %s pages in all." % (
            ht.thousands(d["week_pages"]), state.plural(d["week_papers"], "paper"), ht.thousands(d["total_pages"]))
            if d["week_papers"] else "Only marked example papers so far." if not d["total_pages"] else "No new papers this week. %s pages in the record so far." % ht.thousands(d["total_pages"]))

    def _filter_click(self, sender, **event_args):
        self.which = sender.tag.key
        router.replace("home", self.which if self.which != "all" else None)
        self._load()
        state.focus(self.buttons[self.which])

    def _changed(self, **event_args):
        key = state.focus_key()
        self._load()
        state.refocus(self.notices_panel, key)

    def _sample(self, key, **event_args):
        r = state.call("add_sample_watch", key)
        if r:
            state.toast("Watch filed: %s. %s on your docket." % (r["watch"]["name"], state.plural(r["found"], "finding")), "ok")
            self._load()

    @handle("read_all_button", "click")
    def read_all_button_click(self, **event_args):
        r = state.call("mark_all_read")
        if r:
            state.toast("Marked %s read." % state.plural(r["count"], "filing"), "ok")
            self._load()

    @handle("new_watch_button", "click")
    def new_watch_button_click(self, **event_args):
        from ...Dialogs.WatchEdit import WatchEdit
        r = alert(WatchEdit(), buttons=[], role="app-dialog", large=True)
        if r:
            state.toast("Watch filed. %s on your docket." % state.plural(r["found"], "finding"), "ok")
            self._load()
