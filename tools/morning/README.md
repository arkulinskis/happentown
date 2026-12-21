# The morning run

One button on the PC ("Update HappenTown") fills the website with real council papers:

1. **Collect** (`sources.py`): Montréal public notices (all boroughs), Montréal council agendas and minutes, Riga rules and
   decisions from Latvijas Vēstnesis, Riga construction cases (open data).
2. **Read** (`reader.py`): Claude Code on this PC, with your own login (no API key). It gets the text and no tools.
3. **Check** (`checks.py`): plain code compares the answer with the paper. A quote, number or date that isn't in the paper, or
   a doubt from Claude, holds that finding for you. Items about private people are dropped.
4. **Place** (`places.py`): the two cities' own address files, on this PC. A long street without a number gets no pin.
5. **Send** (`site_api.py` -> `server_code/Intake.py`): only findings, their quoted passages and the source link.

Set up once: `python tools/morning/setup.py`, then create a key at the Clerk's desk and paste it into the window.
Terminal: from `tools`, `%LOCALAPPDATA%\HappenTown\venv\Scripts\python -m morning.run --dry --limit 5`.
Tests: the same Python, `-m morning.test_morning` (no internet). Memory and key: `%LOCALAPPDATA%\HappenTown` (not in git).

Good to know
- A paper is read once and sent once. A failure is tried again next run, four times at most. 60 papers per run.
- It looks 10 days back, or further after a break (45 days at most).
- Council PDFs are found by name (`CODES`, `AGENDAS`). Saint-Léonard's code `Sle` is a guess, not yet seen working.
- riga.lv stopped answering after a few requests, so it isn't used. Extraordinary sittings and the executive committee aren't
  collected either.
- `HT_SITE`, `HT_HOME`, `HT_CLAUDE`, `HT_MODEL` override the website, folder, Claude program and model (for tests).
