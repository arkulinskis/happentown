from anvil import *

from ._anvil_designer import HearingRowTemplate
from ... import ht, router, state


class HearingRow(HearingRowTemplate):
    """A hearing or comment deadline on the court calendar. item = an event from get_hearings / get_docket["soon"].
    The compact version (docket side panel) hides the calendar button and the meta line."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        mon, day, wd = ht.date_parts(it["date"])
        self.mon.text, self.day.text, self.wd.text = mon, day, wd
        n = it["days"]
        when = "today" if n == 0 else ("tomorrow" if n == 1 else "in %d days" % n)
        self.kind.text = "%s %s" % (it["label"], when)
        self.row.classes["is-deadline"] = it["kind"] == "deadline"
        self.row.classes["is-soon"] = n <= 7
        state.set_attr(self.link, "href", router.href("case", it["finding_id"]))
        state.set_attr(self.link, "aria-label", "%s %s: %s" % (it["label"], ht.long_date(it["date"]), it["title"]))
        bits = ["Fictional example" if it.get("demo") else "", it.get("ref"), it.get("address"), it.get("city_label"), it.get("topic_label")]
        self.meta.text = " · ".join([b for b in bits if b])
        compact = bool(it.get("_compact", True))
        self.ics_button.visible = not compact
        self.meta.visible = not compact
        self.line.visible = not compact
        self.line.text = "“%s”" % it["line"] if it.get("line") else "The sentence with this date isn't in the quoted passage. Check the paper."
        self.src.source = None if compact else it.get("source")
        state.set_attr(self.ics_button, "data-key", "ics-" + it["key"])

    @handle("ics_button", "click")
    def ics_button_click(self, **event_args):
        r = state.call("case_ics", self.item["finding_id"])
        if r:
            ht.download_text(r["ics"], r["filename"], "text/calendar")
            state.toast("Calendar file downloaded: open it to add the dates.", "ok")
