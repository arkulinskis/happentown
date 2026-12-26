from anvil import *

from ._anvil_designer import ClientsTemplate
from ... import ht, lifetime, router, state


class Clients(ClientsTemplate):
    """#clients and #clients/<id>/<period> (Operate): clients with many addresses, and a report per client (print, CSV).
    Free: one client with three addresses, with every file. The one-time unlock raises both numbers (ClientBook.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        args = list(args) + ["", ""]
        self.cid, self.period = args[0], args[1] or "30"
        self.list_part.visible, self.one_part.visible = not self.cid, bool(self.cid)
        self.period_box.items = [("Last 7 days", "7"), ("Last 30 days", "30"), ("Last 90 days", "90"), ("Last 12 months", "365")]
        state.set_control_attr(self.period_box, "aria-label", "Papers that entered the record in")
        self.places_panel.add_event_handler("x-changed", self._one)
        self._one() if self.cid else self._list()

    def _list(self):
        self.d = d = state.call("list_clients")
        self.clients_panel.items = d["clients"]
        self.empty.visible = not d["clients"]
        self.limit.text = "%d of %s, up to %d addresses each." % (len(d["clients"]), state.plural(d["max"], "client"), d["max_places"])

    def _one(self, **event_args):
        d = state.call("get_client", self.cid, self.period)
        if d is None:
            router.go("clients")
            return
        self.d, c = d, d["client"]
        self.period = d["period"]
        self.period_box.selected_value = self.period
        self.title.text = c["name"]
        seen = " ".join("%s: last paper entered %s." % (u["city_label"], ht.long_date(u["entered"])) if u["entered"]
                        else "%s: no real paper in the record yet." % u["city_label"] for u in d["updated"])
        self.sub.text = "%s around %s, papers that entered the record in the last %s days. Report of %s. %s" % (
            c["radius_text"], state.plural(c["count"], "address", "addresses"), self.period, ht.long_date(d["today"]), seen)
        self.note.text, self.note.visible = c["note"], bool(c["note"])
        self.places_panel.items = d["places"]
        self.no_places.visible = not d["places"]
        self.print_button.visible = self.csv_button.visible = bool(d["places"])

    @handle("new_button", "click")
    def new_button_click(self, **event_args):
        if len(self.d["clients"]) >= self.d["max"] and not self.d["unlocked"]:
            lifetime.gate("A longer client list")
            return
        from ...Dialogs.ClientEdit import ClientEdit
        c = alert(ClientEdit(), buttons=[], role="app-dialog")
        if c:
            router.go("clients", c["id"])

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        from ...Dialogs.ClientEdit import ClientEdit
        if alert(ClientEdit(client=self.d["client"]), buttons=[], role="app-dialog"):
            self._one()

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        from ...Dialogs.AddAddresses import AddAddresses
        r = alert(AddAddresses(client_id=self.cid), buttons=[], role="app-dialog", large=True)
        if r:
            state.toast("%s added.%s" % (state.plural(r["added"], "address", "addresses"),
                                         " %d need a pin on the map." % r["unknown"] if r["unknown"] else ""), "ok")
            self._one()

    @handle("period_box", "change")
    def period_box_change(self, **event_args):
        self.period = self.period_box.selected_value
        router.replace("clients", self.cid, self.period)
        self._one()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        ht.print_page()

    @handle("csv_button", "click")
    def csv_button_click(self, **event_args):
        r = state.call("client_csv", self.cid, self.period)
        if r:
            ht.download_text(r["csv"], r["filename"], "text/csv")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Delete %s and its addresses? This can't be undone." % self.d["client"]["name"], buttons=[("Delete", True), ("Keep", False)]):
            if state.call("delete_client", self.cid):
                router.go("clients")
