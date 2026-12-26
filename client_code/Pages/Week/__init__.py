import math

import anvil.server
from anvil import *

from ._anvil_designer import WeekTemplate
from ... import ht, lifetime, router, state

TONE = {"granted": "good", "adopted": "good", "refused": "soft", "scheduled": "seal"}
SHORT = {"terraces": "Terrace", "roadworks": "Works", "liquor": "Late hours", "rivals": "Newcomer"}


class Week(WeekTemplate):
    """#week/<watch>/<last day> (Operate): terraces, roadworks, liquor and possible new competitors around one watch, seven days at a
    time. Free: the current seven days of the first watch, with print. The one-time unlock: every watch, earlier weeks, the CSV file."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        args = list(args) + ["", ""]
        self.table.add_event_handler("open_case", self._open)
        state.set_control_attr(self.watch_box, "aria-label", "Which watch")
        self.d: dict = {}
        self._load(args[0], args[1])

    def _load(self, watch, end):
        d = anvil.server.call("get_week", watch, end)
        if not d.get("ok"):
            if d.get("locked"):
                if not self.d:
                    self._load("", "")
                else:
                    self.watch_box.selected_value = self.d["watch"]["id"]
                lifetime.gate("The weekly view for every watch")
            else:
                state.toast(d.get("error"), "error")
            return
        self.d = d
        w = d["watch"]
        for c in (self.bar, self.table_part, self.sections, self.mail_part):
            c.visible = bool(w)
        self.empty.visible = not w
        if not w:
            self.sub.text = ""
            return
        self.watch_box.items = [(x["name"], x["id"]) for x in d["watches"]]
        self.watch_box.selected_value = w["id"]
        self.watch_box.visible = len(d["watches"]) > 1
        self.sub.text = "%s, %s around it. %s to %s. %s" % (
            w["address"], w["radius_text"], ht.long_date(d["start"]), ht.long_date(d["end"]),
            "The record for %s last took in a real paper on %s." % (w["city_label"], ht.long_date(d["entered"])) if d["entered"]
            else "No real paper from %s is in the record yet, so this shows fictional examples." % w["city_label"])
        self.sections.items = d["sections"]
        self.next_button.visible = bool(d["next"])
        self.mail_box.text = d["consent"]
        self.mail_box.checked = d["weekly"]
        self._mail()
        self._flags(w)
        if watch or end:
            router.replace("week", w["id"], d["end"])

    def _mail(self):
        self.mail_line.text = "" if self.d["mail_on"] else "The weekly mail hasn't started. Nothing is sent yet; your yes is kept with its date."
        self.mail_line.visible = bool(self.mail_line.text)

    def _flags(self, w):
        flags = []
        for s in self.d["sections"]:
            for b in s["items"]:
                east = (b["lng"] - w["lng"]) * 111320 * math.cos(math.radians(w["lat"]))
                south = (w["lat"] - b["lat"]) * 111320
                flags.append({"id": b["ref"], "x": east / w["radius"] * 1.95, "z": south / w["radius"] * 1.95, "label": SHORT[s["key"]],
                              "stamp": b["status_label"], "tone": TONE.get(b["status"], "warn"), "filed": b["published"]})
        self.table_part.visible = bool(flags)
        if flags:
            self.table.show({"mode": "watch", "flags": flags[:14]})

    def _open(self, ref, **event_args):
        router.go("case", ref)

    @handle("watch_box", "change")
    def watch_box_change(self, **event_args):
        self._load(self.watch_box.selected_value, self.d["end"])

    @handle("prev_button", "click")
    def prev_button_click(self, **event_args):
        if lifetime.gate("The view of earlier weeks"):
            self._load(self.d["watch"]["id"], self.d["prev"])

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self._load(self.d["watch"]["id"], self.d["next"])

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        ht.print_page()

    @handle("csv_button", "click")
    def csv_button_click(self, **event_args):
        if not lifetime.gate("The spreadsheet file"):
            return
        r = state.call("week_csv", self.d["watch"]["id"], self.d["end"])
        if r:
            ht.download_text(r["csv"], r["filename"], "text/csv")

    @handle("mail_box", "change")
    def mail_box_change(self, **event_args):
        r = state.call("set_weekly", bool(self.mail_box.checked))
        if r:
            state.toast("Saved. You can change this here at any time." if r["weekly"] else "Your yes is withdrawn.", "ok")
