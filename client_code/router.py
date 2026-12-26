"""Page addresses: #name/arg1/arg2 -> a page Form (open_form), with sign-in rules.

Links in templates are plain <a href="#home">; code calls router.go("item", id).

    PAGES[name] = (who may open it, browser-tab title)   who: None = anyone, "guest" = signed out only, "user", "admin"
    NAV = the main menu (header + phone tab bar, signed-in people): (page, label, icon). At most 4.
New page: add it to PAGES, to _form() and (if it belongs in the menu) to NAV.
"""
import anvil
import anvil.js
from anvil.js import window

from . import state

PAGES = {
    "landing": (None, "Montréal and Riga council papers, read for you"),
    "auth": ("guest", "Sign in"),
    "home": ("user", "Your docket"),
    "watches": ("user", "Your watches"),
    "map": (None, "City map"),
    "record": (None, "The record"),
    "case": (None, "Case"),
    "paper": (None, "Paper"),
    "calendar": (None, "Hearings"),
    "desk": ("admin", "Clerk's desk"),
    "street": (None, "Filed on your street"),
    "hood": (None, "Borough pages"),
    "steps": (None, "How to object or support"),
    "corrections": (None, "Corrections"),
    "week": ("user", "Weekly view"),
    "clients": ("user", "Clients"),
    "profile": ("user", "Your profile"),
    "admin": ("admin", "Admin"),
}
NAV = [("home", "Docket", "gavel"), ("watches", "Watches", "eye"), ("map", "Map", "map"), ("record", "Record", "book")]
GUEST_NAV = [("record", "The record", "book"), ("map", "Map", "map"), ("street", "Your street", "home"), ("hood", "Boroughs", "globe")]
APP_NAME = "HappenTown"
_r: dict = {"after": "", "listening": False}


def _form(name):
    """The page's Form class (imported when first needed, so start-up stays quick)."""
    if name == "landing":
        from .Pages.Landing import Landing
        return Landing
    if name == "auth":
        from .Pages.Auth import Auth
        return Auth
    if name == "home":
        from .Pages.Home import Home
        return Home
    if name == "profile":
        from .Pages.Profile import Profile
        return Profile
    if name == "watches":
        from .Pages.Watches import Watches
        return Watches
    if name == "map":
        from .Pages.CityMap import CityMap
        return CityMap
    if name == "record":
        from .Pages.Record import Record
        return Record
    if name == "case":
        from .Pages.Case import Case
        return Case
    if name == "paper":
        from .Pages.Paper import Paper
        return Paper
    if name == "calendar":
        from .Pages.Calendar import Calendar
        return Calendar
    if name == "desk":
        from .Pages.Desk import Desk
        return Desk
    if name == "street":
        from .Pages.StreetPage import StreetPage
        return StreetPage
    if name == "hood":
        from .Pages.Hood import Hood
        return Hood
    if name == "steps":
        from .Pages.Steps import Steps
        return Steps
    if name == "corrections":
        from .Pages.Corrections import Corrections
        return Corrections
    if name == "week":
        from .Pages.Week import Week
        return Week
    if name == "clients":
        from .Pages.Clients import Clients
        return Clients
    from .Pages.Admin import Admin
    return Admin


def parse(hash_text):
    h = (hash_text or "").lstrip("#").lstrip("!").lstrip("/").split("?")[0]
    parts = [window.decodeURIComponent(p) for p in h.split("/") if p]
    return (parts[0] if parts else ""), parts[1:]


def href(name, *args):
    """'#name/arg1/arg2' with every part URL-encoded (row ids contain brackets and commas)."""
    return "#" + "/".join([name] + [window.encodeURIComponent(str(a)) for a in args if a not in (None, "")])


def home_page():
    return "home" if state.me() else "landing"


def show():
    """Open the page for the current address."""
    name, args = parse(window.location.hash)
    if name not in PAGES:
        name, args = home_page(), []
    who = PAGES[name][0]
    if who == "guest" and state.me():
        name, args = "home", []
    elif who in ("user", "admin") and not state.me():
        _r["after"] = window.location.hash
        name, args = "auth", []
    elif who == "admin" and not state.is_admin():
        state.toast("That page is for admins only.", "error")
        name, args = "home", []
    window.document.title = PAGES[name][1] + " · " + APP_NAME
    window.UI_READY = False
    page = _form(name)(args=args)
    anvil.open_form(page)
    shell = getattr(page, "layout", None)
    if shell is not None and hasattr(shell, "refresh"):
        shell.refresh(name)  # Anvil reuses the layout between pages: tell it who is signed in and which page is open
    window.scrollTo(0, 0)
    window.UI_READY = True  # tests and screenshots wait for this


def go(name, *args):
    """Go to a page. Same address again = reload the page."""
    target = href(name, *args)
    if window.location.hash == target:
        show()
    else:
        window.location.hash = target


def replace(name, *args):
    """Change the address without opening anything (a page that switches its own view)."""
    window.history.replaceState(None, "", href(name, *args))


def after_sign_in():
    """Where to go once someone signs in: the page they were heading for, or home."""
    target = _r["after"]
    _r["after"] = ""
    if target and target != window.location.hash:
        window.location.hash = target
    else:
        go("home")


def remember_after(target):
    _r["after"] = target


def _on_hash(event):
    show()


def start():
    if not _r["listening"]:
        window.addEventListener("hashchange", anvil.js.report_exceptions(_on_hash))
        _r["listening"] = True
    show()
