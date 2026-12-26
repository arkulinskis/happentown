from anvil import *

from ._anvil_designer import CityMapTemplate
from ... import ht, router, state


class CityMap(CityMapTemplate):
    """#map/<city> (Operate): every finding in Montréal or Riga as a pin, coloured by its verdict for the signed-in
    person; their watches as circles. The slider shows the city as it stood (or is announced) on any day. Opening a pin goes to the case."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.city = args[0] if args and args[0] in ("mtl", "rix") else "mtl"
        self.leaf.add_event_handler("open_case", self._open)
        self.leaf.add_event_handler("timed", self._tally)
        self.colour = "verdict" if state.me() else "stage"
        self.guest_note.visible = not state.me()
        self._load()

    def _load(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})
        d = state.call("get_map", self.city)
        if d is None:
            return
        self.leaf.show(d)
        self.today = d["today"]
        filed = [p["filed"] for p in d["pins"] if p["filed"]]
        self.first = max(ht.add_days(self.today, -730), min(filed + [ht.add_days(self.today, -90)]))
        self.span = ht.days_between(self.first, self.today) + 300
        state.set_attr(self.slider, "max", self.span)
        self._set_day(self.today)
        mine = len([p for p in d["pins"] if p["level"]])
        self.sub.text = "%s in %s%s." % (state.plural(len(d["pins"]), "finding"), ht.city_label(self.city),
                                         (", %d reaching your watches" % mine) if d["signed_in"] and d["watches"] else "")

    def _set_day(self, iso):
        """Show the city as the papers describe it on that day."""
        n = max(0, min(self.span, ht.days_between(self.first, iso)))
        self.day = ht.add_days(self.first, n)
        ht.set_value(self.slider, n)
        words = ht.long_date(self.day)
        self.day_label.text = "Today, " + words if self.day == self.today else words
        state.set_attr(self.slider, "aria-valuetext", words)
        self._colours()

    def _colours(self):
        ht.seg({"verdict": self.k_verdict, "stage": self.k_stage}, self.colour, {"verdict": "Colour by verdict", "stage": "Colour by stage"})
        self.verdict_keys.visible, self.stage_keys.visible = self.colour == "verdict", self.colour == "stage"
        self.leaf.set_time(self.day, self.colour)
        self._tally()

    def _tally(self, **event_args):
        c = self.leaf.counts()
        self.tally.text = "%d on the map: %d planned, %d under way, %d finished, %d decided without dates, %d refused.%s" % (
            c["shown"], c["planned"], c["underway"], c["finished"], c["decided"], c["refused"],
            " What a paper announces for later, not a forecast." if self.day > self.today else "") if c else ""

    def slide(self, event):
        self._set_day(ht.add_days(self.first, int(event.target.value)))

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self._set_day(ht.add_days(self.day, -91))

    @handle("today_button", "click")
    def today_button_click(self, **event_args):
        self._set_day(self.today)

    @handle("ahead_button", "click")
    def ahead_button_click(self, **event_args):
        self._set_day(ht.add_days(self.day, 91))

    @handle("k_verdict", "click")
    def k_verdict_click(self, **event_args):
        self.colour = "verdict"
        self._colours()

    @handle("k_stage", "click")
    def k_stage_click(self, **event_args):
        self.colour = "stage"
        self._colours()

    def _open(self, finding_id, **event_args):
        router.go("case", finding_id)

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        router.replace("map", "mtl")
        self._load()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        router.replace("map", "rix")
        self._load()
