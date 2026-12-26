"""HappenTown's client helpers: the shared lists (cached from get_meta), dates for the calendar blocks, downloads,
the clipboard. Pages import it as `from .. import ht` (or `from ... import ht` from inside a package Form)."""
import anvil
import anvil.js
import anvil.media
import anvil.server
from anvil.js import window

from . import state

_cache: dict = {"meta": None}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def meta():
    """Cities, topics, roles, radii, levels, kinds (one server call per visit)."""
    if _cache["meta"] is None:
        _cache["meta"] = anvil.server.call_s("get_meta")
    return _cache["meta"]


def city_label(key):
    for c in meta()["cities"]:
        if c["key"] == key:
            return c["label"]
    return key or ""


def date_parts(iso):
    """'2026-12-14' -> ('DEC', '14', 'Mon')."""
    if not iso:
        return "", "", ""
    y, m, d = [int(x) for x in iso[:10].split("-")]
    js = window.Date.UTC(y, m - 1, d)
    wd = int(window.Date(js).getUTCDay())  # 0 = Sunday
    return state.MONTHS[m - 1].upper(), str(d), WEEKDAYS[(wd + 6) % 7]


def long_date(iso):
    if not iso:
        return ""
    y, m, d = iso[:10].split("-")
    return "%d %s %s" % (int(d), state.MONTHS_LONG[int(m) - 1], y)


def download_text(text, filename, mime="text/plain"):
    anvil.media.download(anvil.BlobMedia(mime, text.encode("utf-8"), name=filename))


def copy_text(text):
    """Copy to the clipboard; True if the browser allowed it."""
    try:
        window.navigator.clipboard.writeText(text)
        return True
    except Exception:
        return False


def thousands(n):
    s = str(int(n or 0))
    out = ""
    while len(s) > 3:
        out = "," + s[-3:] + out
        s = s[:-3]
    return s + out


def seg(buttons, current, labels, counts=None):
    """Toggle a row of segment Buttons (role "seg"): buttons = {key: Button}; the current one gets role "on" and
    aria-pressed, labels get a count when counts are given."""
    for key, btn in buttons.items():
        n = None if counts is None else counts.get(key, 0)
        btn.text = labels[key] if n is None else "%s %d" % (labels[key], n)
        btn.role = ["seg", "on"] if key == current else ["seg"]
        state.set_control_attr(btn, "aria-pressed", "true" if key == current else "false")


CENTRE = {"mtl": (45.5088, -73.5878), "rix": (56.9496, 24.1052)}


def set_value(component, value):
    """Move a plain <input> (the date sliders); leaves it alone when it is already there, so a drag isn't interrupted."""
    node = anvil.js.get_dom_node(component)
    if str(getattr(node, "value")) != str(value):
        setattr(node, "value", str(value))


def print_page():
    getattr(window, "print")()


def add_days(iso, n):
    """'2026-12-20', 7 -> '2026-12-27'."""
    y, m, d = [int(x) for x in iso[:10].split("-")]
    return str(window.Date(window.Date.UTC(y, m - 1, d + int(n))).toISOString())[:10]


def days_between(a, b):
    def day(iso):
        y, m, d = [int(x) for x in iso[:10].split("-")]
        return window.Date.UTC(y, m - 1, d)
    return int(round((day(b) - day(a)) / 86400000))
