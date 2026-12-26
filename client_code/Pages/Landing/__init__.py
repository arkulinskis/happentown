from anvil import *

from ._anvil_designer import LandingTemplate
from ... import ht, lifetime, router, state

# The app's pitch video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "8FyhKsHgNuc"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "LT17lHQWg3Q"
# Where each example paper stands on the table model (x, z), its flag's short word, and the buildings the marker can visit.
SPOTS = {"HT-MTL-0417": (-3.5, -0.42, "Terrace"), "HT-MTL-0401": (-1.5, -0.45, "Terrace"), "HT-MTL-0470": (-1.5, -0.45, "Terrace"),
         "HT-MTL-0472": (0.0, -0.5, "Restaurant"), "HT-MTL-0421": (-0.95, 1.2, "Extension"), "HT-MTL-0422": (2.0, 1.15, "Late hours"),
         "HT-MTL-0471": (2.75, 0.3, "Gas main"), "HT-MTL-0430": (1.4, -2.5, "Street works"), "HT-MTL-0424": (-4.7, 0.85, "Parking")}
SPARE = [(-3.5, -0.42), (-1.5, -0.45), (0.0, -0.5), (-0.95, 1.2), (2.0, 1.15), (2.75, 0.3), (1.4, -2.5), (-4.7, 0.85), (4.0, -0.5)]
PLACES = {"cafe": (-2.75, -1.45), "hotel": (2.95, -1.55), "home": (-0.55, 1.95)}
RING = 1.95
TONE = {"granted": "good", "adopted": "good", "refused": "soft", "scheduled": "seal"}


class Landing(LandingTemplate):
    """#landing (Persuade): the promise beside a city block on a table (move the marker, drag the date, open a flag), the exhibit
    (a page being read and stamped), the three verdicts, what people use it for, the FAQ and the videos."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        if me:
            state.set_attr(self.band_link, "href", "#watches")
        stats = state.call_quiet("get_stats")
        if stats and stats.get("real_pages"):
            self.pages_label.text = "%s pages read so far" % ht.thousands(stats["real_pages"])
        elif stats:
            self.pages_label.text = "You see marked examples until the first real pages are read"
        self.price_line.text = ("One payment, no monthly plan, opens the weekly view for every watch and room for many clients."
                                if lifetime.gate_on() else "So is everything else at the moment.")
        self._table()

    # ---- the city block
    def _table(self):
        d: dict = state.call_quiet("get_block") or {"flags": [], "today": ""}
        self.today, self.key = d["today"], "cafe"
        flags: list = []
        found: list = list(d["flags"])
        for i, f in enumerate(found):
            x, z, word = SPOTS.get(f["id"]) or (SPARE[i % len(SPARE)] + (f["topic_label"].split(" ")[0],))
            flags.append(dict(f, x=x, z=z, label=word, stamp=f["status_label"], tone=TONE.get(f["status"], "warn"),
                              works=f["topic"] == "roadworks" and bool(f["starts"])))
        self.flags = flags
        self.demo_label.text = "A made-up block with fictional example papers." if d.get("demo") else "A made-up block with real papers from the record, not at their real places."
        self.table.add_event_handler("open_case", self._open)
        self.table.add_event_handler("moved", self._moved)
        state.live(self.count_label)
        for key, btn in (("cafe", self.m_cafe), ("hotel", self.m_hotel), ("home", self.m_home)):
            btn.tag.key = key
            btn.add_event_handler("click", self._press)
        self.day = self.today
        self._draw()

    def _up(self):
        """Papers out on that day. A later paper of the same file takes the place of the earlier one."""
        out = [f for f in self.flags if f["filed"] <= self.day]
        return [f for f in out if not any(o["filed"] > f["filed"] and set(o["numbers"]) & set(f["numbers"]) for o in out)]

    def _draw(self):
        up = self._up()
        self.table.show({"mode": "block", "marker": self.key, "flags": up})
        self.table.set_day(self.day)
        self._words(up)

    def _words(self, up):
        ht.seg({"cafe": self.m_cafe, "hotel": self.m_hotel, "home": self.m_home}, self.key, {"cafe": "Café", "hotel": "Hotel", "home": "Home"})
        x, z = PLACES[self.key]
        near = [f for f in up if ((f["x"] - x) ** 2 + (f["z"] - z) ** 2) ** 0.5 <= RING]
        words = ht.long_date(self.day)
        self.day_label.text = "Today" if self.day == self.today else words
        state.set_attr(self.slider, "aria-valuetext", words)
        self.count_label.text = "%s inside the %s's circle" % (state.plural(len(near), "finding"), {"cafe": "café", "hotel": "hotel", "home": "home"}[self.key])
        self.flags_panel.items = sorted(near, key=lambda f: f["filed"], reverse=True)

    def slide(self, event):
        if self.today:
            self.day = ht.add_days(self.today, int(event.target.value) - 90)
            self._draw()

    def _press(self, sender, **event_args):
        self._moved(sender.tag.key)

    def _moved(self, key, **event_args):
        self.key = key
        self.table.set_marker(key)
        self._words(self._up())

    def _open(self, ref, **event_args):
        router.go("case", ref)

    def _play(self, event):
        """Swap the pitch video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="HappenTown video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play_howto(self, event):
        """Swap the how-to video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="HappenTown how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')
