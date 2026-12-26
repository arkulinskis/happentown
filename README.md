# HappenTown

**Every page of the city, read for you.** Montréal and Riga publish thousands of pages of minutes, agendas, permit
registers, bylaws and public notices every year. HappenTown reads them, files every agenda item as a *finding* on the
map, and tells restaurants, landlords, hotels and neighbours which findings reach the places they watch: "a terrace
permit was filed next to your restaurant." A natural add-on for PlanPlate, Good Landlord and ArviStay.
Built on [Anvil](https://anvil.works) as native Anvil Forms (Python + HTML templates, a layout, custom components,
RepeatingPanels). The look is a courtroom: walnut bench, brass rail, ivory court paper, rubber verdict stamps.

- **App repo:** github.com/arkulinskis/happentown (branch `master`). Anvil pulls `master`.
- **Live:** https://happentown.arkvital.com (Anvil app BNCJ4MCUWBCY7CL4).
- **Feedback:** Prepsto link `69wbt9u` ("Submit feedback" in the footer and the account menu).

## What it does

**The record (public, no account needed)**
- Every finding and every paper, searchable by words, street or file number, by city (Montréal, Riga, both) and by
  topic (12 topics: building permits, zoning, terraces, roadworks, liquor & late hours, short-term rentals, heritage,
  trees & parks, events & noise, taxes & budget, rental housing, parking & transit). Findings / Papers tabs, Show more.
- **A case** (`#case/<id>`): the plain-English summary, the original sentence highlighted on its page ("p. 214 of 388")
  in French or Latvian, exhibits (seats, storeys, hours...), deadline and hearing, what you can do, who to write to,
  a small map, nearby findings within 600 m, a link to the whole paper and the source.
- **A paper** (`#paper/<id>`): who published it, kind, date, pages, its findings in page order and its text.
- **The city map** (`#map/<city>`): every finding as a pin (Leaflet + OpenStreetMap), coloured by verdict for members,
  your watches as dashed circles; "Open the case" from each pin's popup.
- **Hearings and deadlines** (`#calendar`): the court calendar, soonest first, each with **Add to calendar** (.ics).
- **A letter to the clerk** (dialog): drafted in English, French or Latvian, with your position (object / support /
  ask), the file number, address, deadline and your watched address; copy or download, nothing is sent by the app.

**Members**
- **Watches** (`#watches`): a notice of interest = city, address (found in the street gazetteer), circle (150 m to
  2 km), who you are (restaurant, landlord, hotel, resident: presets the topics and names the partner app) and topics.
  Edit, pause, delete, open on the map; up to 12; one-click example watches.
- **The docket** (home): every finding that reaches a watch, stamped with a verdict:
  *Affects you* (inside the circle, a topic you follow), *Worth a look* (inside on another topic, or your topic just
  outside), *For the record* (your topic further out in your borough, or a city-wide rule like a rental bylaw).
  Filters All / Affects you / Worth a look / For the record / Unread / Saved, Mark all read, Save to the binder,
  Coming up (next hearings), This week in the record.
- On a case: **why it reaches you** (distance, circle, topic, role hint), a private note, Save to binder.

**Source, follow-up and steps (public)**
- **The sentence beside every claim** (`Sources.py`, `SourceLine`): each summary, date and status opens its quoted sentence, page and
  paper. When the date isn't in the quoted passage the line says so.
- **What happened next** on a case: papers joined by a printed file number are certain, by the same address "may be the same file".
  No later paper = "No decision found yet". Members follow a file (`Follow.py`); the docket says what happened.
- **How to object or support** (`#steps`, `HowTo.py`): steps per kind of file and city, each with its official page and what is unclear.
- **Report a misreading** on a case: one press, no identity stored; the clerk answers at the desk; corrections are public (`#corrections`).
- **Filed on your street** (`#street`): one printed page around an address with a QR code. Real papers only, never demo ones.
- **Borough pages** (`#hood`, public HTML at `/week/<city>/<borough>[/<last day>]`): seven days, made when opened.
- **The map's date slider**: every file's stage on a day. Only printed days count as works under way.

**Weekly view and clients (members; the $49 one-time unlock widens them)**
- **Seven days around your address** (`#week`, `Weekly.py`): terraces, roadworks, liquor, possible newcomers. Free: this week for the
  first watch. A yes to the weekly mail is stored with its date and wording; nothing is sent until an admin switches it on.
- **Clients** (`#clients`, `ClientBook.py`): lists of addresses with a printed report and a CSV. Free: 1 client, 3 addresses.
- **Private calendar address** (`CalendarFeed.py`) and .ics with your own dates. **Put the pin on the building** for exact distances.

**Admin**
- **The clerk's desk** (`#desk`): enter a paper (city, kind, body, title, English title, date, pages, source, text).
  The reader drafts findings: rules always (agenda items split, topic by FR/EN/LV keywords, street from the gazetteer,
  dates, status, the sentence to highlight), then Claude when the App Secret `anthropic_api_key` is set. Keep / edit /
  drop each draft, **Enter into the record**: every watch is judged at once. Remove a paper (and its findings/notices).
- **The morning run** (`tools/morning`, on the owner's PC): one desktop button collects the official Montréal and Riga papers,
  has Claude read them, checks the result against the text and enters it here through the upload door (`Intake.py`,
  key made at the desk). Details: `tools/morning/README.md`.
- Admin page: overview (papers, findings, watches), feedback, users, demo data, Lifetime / Item sales / Paid plans kits.

**Demo:** 15 fictional papers on real streets, 50 findings, 62 streets in
the gazetteer, 6 example watches. Every demo paper title says it is a fictional example; findings carry a Demo tag.
Dates are relative, and the demo reloads weekly so hearings stay in the future (people's read/saved/notes are kept).

## Setting it up in Anvil (once)

1. Anvil editor: **Create app → Clone from GitHub**, paste `https://github.com/arkulinskis/happentown`.
2. Check the **Users** service (email + password, Continue with Google, sign-up on).
3. Accept the **Schema Mismatch** alert with **"The schema of the source code is correct"**.
4. **App Secrets**: create `admin_emails` = your email (never written in the code). Optional: `anthropic_api_key` for
   the Claude reader at the clerk's desk (without it the rules reader works alone). Run it, sign in with **Continue
   with Google** using that email (it becomes the admin), then **Publish**.
5. Admin status report (users, rows, errors): `/_/api/admin/status` while signed in as an admin.
6. Lifetime access ($49 once, `lifetime_config.PRICE` is in dollars; optional): everything stays free until you add the App Secret `stripe_secret_key`.
   Steps: `APP_MAKER/money/lifetime/STRIPE_SETUP.md`.

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/) | Outside web service | The free map pictures behind the Leaflet maps. |
| [Claude API](https://docs.anthropic.com) | Outside web service | Anthropic's API for Claude models. |
| [Stripe Payment Links](https://stripe.com/payments/payment-links) | Outside web service | A ready-made Stripe checkout page for one product or price, shared as a link. |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Cormorant Garamond, Figtree, Marcellus |

**Built into the browser:** Canvas 2D, Geolocation, localStorage, Clipboard.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil Media.

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/happentown/SKILL.md`. In short:

```
python tools/check.py                    # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/content_check.py         # the demo record: highlights in excerpts, excerpts in papers, points in cities
python -I tools/ui_test.py               # the real app in the Anvil App Server (Docker) driven by headless Chrome
python -I tools/ui_test.py --shots DIR   # + screenshots of every page (desktop/phone, light/dark, guest/member)
git push origin master                   # deploy
```

## Project layout

```
client_code/    startup.py, router.py, state.py, ht.py (meta cache, dates, downloads, seg buttons), auth.py, legal.py
                Layouts/Shell; Pages/ Landing, Home (docket), Watches, CityMap, Record, Case, Paper, Calendar, Desk,
                Profile, Admin, Auth; Components/ Stamp, LeafMap, Exhibit; Items/ NoticeCard, FindingRow, PaperRow,
                HearingRow, WatchCard, TopicChip, SampleButton, FactRow, ReasonRow, DraftRow, DeskPaperRow, ...;
                Dialogs/ WatchEdit, Letter (+ payment kits)
server_code/    Gazette (cities, topics, roles, the judging rules, gazetteer lookup), Record (public record, case, map,
                calendar, .ics, letters), Docket (notices), Watches, Reader (rules + Claude reader, clerk's desk),
                DemoData + demo_content, common, Accounts, Admin, Feedback, SchemaCheck, legal_server
theme/assets/   app.css (tokens + HappenTown section at the end), ht-map.js (map engine), leaflet.js/.css (vendored
                1.9.4), app-kit.js, theme.css (spinner), icon.svg + PNG icons
tools/          check.py, assets.py, content_check.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```
