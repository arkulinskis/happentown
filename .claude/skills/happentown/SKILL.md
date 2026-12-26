---
name: happentown
description: Context, workflow and recipes for HappenTown (folder happentown), the user's Anvil app built as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels). It reads Montréal and Riga council papers (minutes, permits, zoning, bylaws, notices) and tells people which findings reach the places they watch. Load this before any feature request, bug fix, restyle, content change or deploy for this app.
---

# HappenTown: working on the app

**What it is:** "Every page of the city, read for you." A clerk (admin) enters council papers at the Clerk's desk; the reader turns each agenda item into a *finding* (topic, street, point, dates, highlighted sentence). Members file *watches* (address + circle + role + topics); every finding is judged against every watch and lands on the member's *docket* stamped Affects you / Worth a look / For the record. Everyone can browse the record, map, calendar, cases and papers without an account. Audiences: restaurants (PlanPlate), landlords (Good Landlord), hotels (ArviStay), neighbours.

**Where it lives:**
- Folder `C:\Users\arkvi\Documents\CLAUDE\happentown\` = the git clone of **github.com/arkulinskis/happentown**, branch `master`.
  "git" layout: the folder *is* the Anvil app. Anvil pulls master; pushing is the deploy. Live: https://happentown.arkvital.com.
- Made from `C:\Users\arkvi\Documents\CLAUDE\APP_MAKER\template-forms` (native Anvil Forms, Nov 2026). Anvil's own agent
  skills describe the same model: `client-forms`, `data-models`, `server-code`, `client-modules`, `anvil-yaml`
  (github.com/anvil-works/anvil-agent-references; see APP_MAKER/ANVIL_NOTES.md, "Native Anvil Forms").
- **README.md** lists every feature. Keep it up to date.

**What the user wants:** "the design should remind the user of a courtroom" and "be creative". Direction: walnut bench header (`--ht-wood` #3b2618) with a brass rail (`--ht-brass`), ivory court paper surfaces with ruled lines, green baize brand #1f4a3a, red seal ink `--ht-seal` for Affects you, amber for Worth a look, green for For the record. Cormorant Garamond (display), Figtree (body), Marcellus (stamps only). Squarer radii (6/4 px). Landing hero = the Exhibit: a page of minutes scanned, the sentence highlighted, the stamp landing, the note sliding in (CSS only, reduced-motion fades). Demo content must stay clearly fictional (titles say so, Demo tags). Claude assumes
details and builds; Claude deploys. Mobile-first: every page must fit 390 px. Light and dark.

## Workflow for any change

1. `git pull --ff-only` (Anvil commits "Edited ..." when the user changes something in the IDE; read those commits).
2. Edit: a page's template and Python side by side (`client_code/Pages/X/form_template.html` + `__init__.py`).
3. `python tools/check.py` (no -I) -> **ALL CHECKS PASSED**: Anvil's validator (`anvil validate`, type-checks every
   template and Python file against Anvil's API), JS syntax, asset hashes (`tools/assets.py`), server tests.
   Needs the Anvil CLI once: `npm install -g @anvil-works/anvil-cli`.
4. `python -I tools/ui_test.py` (Docker Desktop running) -> **ALL UI TESTS PASSED**: the folder runs as-is in the
   open-source Anvil App Server (container `happentown-dev`) and headless Chrome walks tools/ui/flow.js, phone.js
   (true 390 px, no sideways scroll), admin.js and a11y.js (axe-core WCAG 2.2 AA on every page, light + dark, plus
   keyboard checks). Client edits show on reload; server edits need `--restart`. `--only a11y.js` runs one script.
   `--shots DIR` = screenshots of every page, desktop + phone, light + dark, guest + member: Read them.
5. Commit only your files as arkulinskis with the Co-Authored-By line; `git push origin master`.
   New tables/columns: tell the user to accept the **Schema Mismatch** alert ("The schema of the source code is correct").

## Architecture

```
anvil.yaml                 startup: module `startup`; db_schema; services; head_html (fonts, Prepsto, theme assets with ?v=)
client_code/
  startup.py               get_me, Privacy & Terms kit, router.start()
  session_guard.py         expired server session -> quiet reload at the same address (start() first in startup.py);
                           server_code/KeepAlive.py session_ping; test: python -I tools/session_test.py
  router.py                PAGES (who may open each page), NAV (main menu), _form (page -> Form), go/href/replace
  state.py                 me(), call() (expected {"ok": False} -> toast + None), toast(), store, set_attr, dates
  auth.py                  sign in / up / reset / Continue with Google / sign out
  legal.py                 Privacy & Terms (installed from APP_MAKER/legal-kit; don't edit here)
  Layouts/Shell            header + account menu + footer + phone tab bar; slot "content"; refresh(page)
  ht.py                    meta() cache (get_meta), city_label, date_parts/long_date, download_text, copy_text, seg()
  Pages/                   Landing, Home (= the docket), Watches, CityMap (#map/<city>), Record (#record/<city>/<tab>),
                           Case (#case/<id>), Paper (#paper/<id>), Calendar (#calendar/<city>/<all|mine>),
                           Desk (#desk, admin), Auth, Profile, Admin
  Components/              Stamp (level, text), LeafMap (wraps theme/assets/ht-map.js; show(data), event open_case),
                           Exhibit (the landing hero, static HTML + CSS animation)
  Items/                   NoticeCard, FindingRow, PaperRow, HearingRow (item _compact), WatchCard, TopicChip,
                           SampleButton (raises x-sample), FactRow, ReasonRow, DraftRow, DeskPaperRow (+ template rows)
  Dialogs/                 WatchEdit(watch=None), Letter(case) (+ payment kit dialogs)
server_code/               Gazette (CITIES, TOPICS, ROLES, RADII, LEVELS, judge(), find_place(), get_meta),
                           Record (public: get_stats, get_record, get_case, get_paper, get_map, get_hearings, case_ics,
                           draft_letter), Docket (match_watch/match_finding, get_docket, set_read/saved/note,
                           mark_all_read), Watches, Reader (rules + Claude; read_paper, publish_paper, admin),
                           DemoData + demo_content (plain data, no anvil imports), common, Accounts, Admin, Feedback
theme/assets/              app.css (tokens + pages + the role layer), icons.css (generated), app-kit.js, theme.css
                           (loading spinner), icon.svg + PNGs (tools/make_icons.py)
tools/                     check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```

## How things are done here

- **Page** = `client_code/Pages/X/` with `<anvil-form layout="HappenTown.Layouts.Shell"><anvil-block slot="content">`
  and `class X(XTemplate)` taking `args=()` (the URL parts after `#x/`). Register it in router.py: `PAGES`, `_form`,
  and `NAV` if it belongs in the menu (max 4). Add its address to tools/ui/phone.js and its journey to flow.js.
- **The layout is reused between pages** (open_form keeps the Shell when the layout matches): anything in the Shell
  that depends on the user or the page goes in `Shell.refresh(page)`.
- **Navigation** = plain `<a href="#page">`; in code `router.go("page", arg)`; build links with `router.href`.
- **Static copy** = plain HTML in the template. **Text that changes** = a `Label` (role for the look).
- **Actions** = Anvil `Button` + `@handle("name", "click")`, roles `["btn", "btn-primary", "ic-plus"]`. Button roles
  are aliases of `.ui-btn` in app.css: `btn-primary`, `btn-ghost`, `btn-danger` + `btn-solid`, `btn-sm`, `btn-lg`,
  `btn-icon`, `btn-block`. Icons: role `ic-<name>` on Buttons/Links, `<i class="ic ic-<name>">` in HTML
  (names in app-kit.js `UI.ICONS`; add one there and run tools/build_icons.py).
- **Inputs** = TextBox / TextArea / DropDown / CheckBox (styled by app.css through `.ui input`, `.ui textarea`).
  Read `.text` / `.selected_value` / `.checked`; `pressed_enter` for Enter.
- **Plain HTML that changes** = `anvil:name="x"`, then `self.x.visible`, `self.x.classes["on"] = ...`,
  `self.x.style[...]`; attributes with `state.set_attr(self.x, "href", ...)`. Native clicks:
  `anvil:on-dom:click="self.x_click"` + `def x_click(self, event)`.
- **Lists** = `RepeatingPanel` + an `Items/` Form; never build repeated HTML strings. Bind fields in the item template
  (`bind:text="self.item['title']"`). Grid/flex CSS goes on the panel's items container: `.anvil-role-<role> > div`.
  Item -> page: `self.parent.raise_event("x-something", ...)` + `panel.add_event_handler("x-something", ...)`.
  Role `contents` lets a panel's items join the surrounding grid.
- **Dialogs** = a Form in `Dialogs/`, `alert(Form(...), buttons=[], role="app-dialog")`; it closes itself with
  `self.raise_event("x-close-alert", value=...)`. Yes/no: `confirm(text, title=..., buttons=[("Cancel", False), ("Delete", True)])`.
- **Toasts** = `state.toast(msg, "ok" | "error")` (Anvil Notification with roles).
- **Server calls** = `state.call("fn", ...)` for normal flows (expected `{"ok": False, "error"}` -> toast, returns None);
  a page that shows a friendly state instead (not found, private) calls `anvil.server.call` and checks `ok` itself.
  Server functions: `@anvil.server.callable(require_user=True)`, `C.require_user()` / `C.require_admin()`, ownership
  checks, return plain dicts (`C.ok(...)` / `C.fail("...")`), never other people's emails. Tables are `client: none`.
- **JavaScript** only for engines Python is too slow for (canvas, SVG drawing, WebGL, audio, maps, PDF): put it in
  `theme/assets/<name>.js`, load it in head_html (then `python tools/assets.py`), wrap it in one Python module
  (`from anvil.js import window`) and/or a `Components/` custom component. Little Hero Books is the worked example.

- **Accessibility (WCAG 2.2 AA, the legal bar; 2026-11-04)**: tools/ui/a11y.js runs axe-core on every page (light +
  dark, guest + member) and fails on serious problems; add new pages to its PUBLIC/MEMBER lists. The rules:
  - Text colours reach 4.5:1 on every surface: check new tokens (`--c-faint`, `--c-accent` used as text, status
    colours on their `-soft` fills). Text on good/bad/warn fills is `var(--c-on-status)` (white light, ink dark).
  - Every field has a name: wrap it in `<label class="ui-field"><span>Caption</span>...</label>`, or
    `state.set_control_attr(box, "aria-label", "...")` when the caption isn't a label (set it AFTER `.items` on a
    DropDown: Anvil rebuilds the select). Name/email/phone/password get `autocomplete` (set_control_attr).
  - The page's title Label is a heading: `state.heading(label, 1)` (one per page; Labels render as divs).
  - Toggle buttons say they're on: `.ui-seg` buttons get aria-pressed from the "on" class automatically (app-kit.js);
    elsewhere `state.set_control_attr(btn, "aria-pressed", ...)`. Never `role="tablist"` without real tabs.
  - Messages that appear are read out: roles msg-error/msg-note get role alert/status automatically; other changing
    Labels: `state.live(label)`. Hidden text just for screen readers: Label role `sr`.
  - When a click redraws a RepeatingPanel, keep the keyboard's place: give the item's button a `data-key` and call
    `state.refocus(panel, key)` after the event (PlanPlate's Items/Chip). Buttons have no `.focus()`: `state.focus(btn)`.
  - Images: content images get real alt text (photos: their caption); decorative ones `alt=""`; a Button icon image
    is set to alt="" automatically. Hidden anti-spam fields: `tabindex=-1`, `autocomplete=off`.

- **Design kit (2026-11-05)**: `APP_MAKER/design/README.md` is the bar for every visual change (craft floor, the
  "AI-made" tells, motion rules, worst-case data). app.css carries its CSS between `design-kit:start/end` (easing and
  duration tokens, browser surfaces, text wrapping, press feedback, gentle reduced motion): every transition uses
  `--ease-*` / `--dur-*`, no `ease-in`, no `transition: all`, no eyebrow labels, no gradient text. Checks:
  `python -I APP_MAKER/tools/design_check.py happentown` (source; check.py prints its summary) and tools/ui/design.js
  (rendered, desktop + phone, inside ui_test.py; add new pages to its PUBLIC/MEMBER). Deliberate exceptions:
  `design-ok: <rule>` comment on the line.

## Recipes

- **The judging rules** live in one place, `Gazette.judge(watch, finding)`. Change them there, then the server tests
  (ana's bistro must still get the 4517 Saint-Denis terrace as Affects you). Saving a watch calls `Docket.match_watch`;
  publishing a paper calls `Docket.match_finding` for each finding; notices keep read/saved/note across re-matches.
- **A new city:** CITIES, CITY_CENTRE, CITY_BOX in Gazette; streets in demo_content.PLACES (bump
  `DemoData.PLACES_VERSION`); keywords in `Reader.KEYWORDS` if it's a new language; letters in `Record.LETTERS`.
- **A new topic:** Gazette.TOPICS (+ CITY_WIDE if it's a city-wide rule), Reader.KEYWORDS, role presets in ROLES.
- **Demo content:** server_code/demo_content.py (dates relative: days_ago, hearing_in_days, deadline_in_days), then
  `python -I tools/content_check.py`. Keep it fictional: no real applicants; titles say "fictional example".
- **The morning run** (`tools/morning`, read its README.md first): the owner's PC collects real papers, reads them with Claude
  Code and posts to `server_code/Intake.py` (`/_/api/intake/ping|paper`, header X-Intake-Key). A new source = a class in
  sources.py with `list` and `text`, added to `ALL`. New topic or status: also `reader.py` (test_morning.py compares the lists).
- **The Claude reader:** `Reader.claude_pass` (raw HTTP to the Messages API, structured output, falls back to the
  rules on any error). It only ever sends public paper text. Model/version constants at the top of Reader.py.

- **New table or column:** `db_schema` in anvil.yaml (same shape as the existing tables, `client: none`), then add it
  to server tests. Deploy, then the Schema Mismatch step. Personal data -> the legal kit (below).
- **New server function:** in a server module + tests in tools/testing/test_server.py (happy path, bad input,
  someone not allowed; public ones in `PUBLIC`).
- **Demo content:** DemoData.py (`is_demo=True`, `DEMO_TABLES`, children first).
- **Restyle:** tokens at the top of app.css (light and dark blocks), fonts in head_html, the spinner in theme.css
  (`python -I APP_MAKER/tools/loaders.py apply happentown <preset>`), `LEGAL_THEME` in startup.py.
- **Icon:** edit theme/assets/icon.svg, `python -I tools/make_icons.py`, then `python tools/assets.py`.

## New Dawn parts (2026-12-26)

- Never state more than the paper says: `Sources.source()` finds the sentence with a date and answers honestly when it isn't quoted;
  a missing outcome is "No decision found yet"; file-number matches are certain, address matches "may be the same file" (`Follow.py`).
- `Street.py` never uses demo papers. Private persons are filtered in one place: every public page, export and print starts from the record's own filter.
- `lifetime_config.PRICE` is in DOLLARS. Record, sources, deadlines, steps, corrections, following: never locked.
- The weekly mail never starts by itself (`Weekly.weekly_mail_switch`, needs a sender's postal address; consent text and date per person).
- `#week` and `#clients` only change their own address when the visitor picks another watch or week.
- 3D: `theme/assets/hap-nd.js` (`HapTable`, on `ND.stage`); `BlockTable` wraps it. New CSS prefix `hn-` in `hap-nd.css`, print rules at its end.
- A custom component has no working `visible`: add it to a LinearPanel when needed (see `WatchEdit.pin_slot`).

## Gotchas

- The validator types dict values strictly: demo_content lists are annotated `: list`; start Form attributes as `{}`
  not `None`; an `<h2 anvil:name>` is an HtmlComponent (no `.text`): put a Label inside instead.
- Row ids contain brackets and commas: always build links with `router.href()` (URL-encoded).
- Custom component events: wire with `add_event_handler` (as CityMap/Case do with LeafMap's open_case).
- Labels inside a `<p>` render as blocks: `.cs-quote` forces them inline (app.css).
- The map needs internet for tiles (OpenStreetMap); pins and circles still draw without it. Dark mode inverts tiles.
- Both Docket (Home) and the desk used `dk-`: the desk is `ck-` now. Keep page prefixes unique.

- The local App Server (1.18) lags hosted Anvil: no `HtmlComponent.attrs` (use state.set_attr), `Notification(role=)`
  raises (state.toast falls back), notifications are `.anvil-alert[data-notify]`, components are wrapped in
  `<anvil-dropzone>` (app.css: `display: contents`). app.css styles both. Test on hosted Anvil too for big changes.
- Anvil's alert() without `large=True` is a 300 px modal: our role `app-dialog` widens it.
- Headless Chrome: Anvil's service worker breaks reused profiles (drive.mjs bypasses it); phone width needs device
  emulation (`MOBILE=390,844`), windows can't go below ~500 px.
- `require_secure_passwords` rejects leaked passwords: tests use random ones.
- Heredocs in the Bash tool mangle quotes: write files with the Write tool.
- A script's `el.focus()` doesn't always match `:focus-visible`, so tests check focus rings through the CSS rules,
  not computed styles. Never put `outline: none` on `input:focus` without `:not([type=checkbox]):not([type=radio])`.
- Never write Anvil's theme-colour token pattern (percent, `color:`, name, percent) in theme.css.

## Privacy & Terms (legal kit)

From `C:/Users/arkvi/Documents/CLAUDE/APP_MAKER/legal-kit`: change `apps/happentown.json`, then there
`python -I build.py happentown && python -I install.py happentown` (writes theme/assets/legal-kit.js,
client_code/legal.py, server_code/legal_server.py and the head_html tag), then `python tools/assets.py` and deploy.
Sign-up keeps the tick box (`legal.consent_field()` in Pages/Auth). Feedback = Prepsto only ("Submit feedback").
- Client and server modules share ONE Python package: a server module can't have the same name as a client
  package or module (server `Items.py` + client `Items/` = "Cannot resolve imported module"). The template's example
  server module is `ExampleItems.py` for that reason.
