"""The hearings and deadlines that reach your own watches: a file to download, or a private address a calendar app can subscribe to.

The address holds a long random key. It gives dates and public findings only (no watch names, no address of yours, no email), and "Make a new address"
closes the old one. Deleting the account's row here closes it too.
"""
import datetime as dt
import secrets

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import DemoData


def prefs(user):
    """The person's one settings row (call inside a transaction when it may be created)."""
    row = app_tables.member_prefs.get(user=user)
    if row is None:
        row = app_tables.member_prefs.add_row(user=user, feed_key="", weekly=False, weekly_text="", weekly_at=None, weekly_key="",
                                              weekly_sent="", created=C.now())
    return row


def my_findings(user, past=False):
    """Findings that reach the person's watches or that they follow, with a date to come."""
    today = C.now().date()
    out = {}
    for n in app_tables.notices.search(user=user):
        f = n["finding"]
        if f is not None:
            out[f["ref"]] = f
    for r in app_tables.follows.search(user=user):
        f = app_tables.findings.get(ref=r["ref"])
        if f is not None:
            out[f["ref"]] = f
    first = today - dt.timedelta(days=60 if past else 0)
    rows = [f for f in out.values() if any(d is not None and d >= first for d in (f["deadline"], f["hearing"]))]
    rows.sort(key=lambda f: min(d for d in (f["deadline"], f["hearing"]) if d is not None))
    return rows


@anvil.server.callable(require_user=True)
def my_calendar_file():
    from . import Record as R
    me = C.require_user()
    text, n = R.ics_of(my_findings(me), "HappenTown: my watches")
    if not n:
        return C.fail("None of your watches has a hearing or deadline coming up.")
    return C.ok(ics=text, count=n, filename="happentown-my-watches.ics")


def feed_url(key):
    return "%s/_/api/calendar/%s" % (_origin(), key) if key else ""


def _origin():
    from . import Street
    return Street.site()


@anvil.server.callable(require_user=True)
def get_feed():
    me = C.require_user()
    row = app_tables.member_prefs.get(user=me)
    return {"url": feed_url(row["feed_key"]) if row is not None and row["feed_key"] else ""}


@anvil.server.callable(require_user=True)
@tables.in_transaction
def make_feed():
    """A new private address; the old one stops working."""
    row = prefs(C.require_user())
    row["feed_key"] = secrets.token_urlsafe(24)
    return C.ok(url=feed_url(row["feed_key"]))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def stop_feed():
    prefs(C.require_user())["feed_key"] = ""
    return C.ok()


@anvil.server.http_endpoint("/calendar/:key", methods=["GET"])
def calendar_feed(key="", **kw):
    from . import Record as R
    row = app_tables.member_prefs.get(feed_key=key) if isinstance(key, str) and len(key) > 20 else None
    if row is None or row["user"] is None or row["user"]["enabled"] is False:
        return anvil.server.HttpResponse(404, "This calendar address was closed. Make a new one at HappenTown, on the calendar page.")
    DemoData.ensure_loaded()
    text, _n = R.ics_of(my_findings(row["user"], past=True), "HappenTown: my watches")
    resp = anvil.server.HttpResponse(200, text)
    resp.headers["Content-Type"] = "text/calendar; charset=utf-8"
    resp.headers["Cache-Control"] = "private, max-age=3600"
    return resp
