# Other Scripts — CLI, not GUI

These are real scripts you built, but they're command-line tools, not
tkinter apps, so they don't fit the GUI toolbox above.

## AI_Studio_Renamer.py (+ _Dry.py / _Live.py variants)

Renames/links files in a Google Drive folder based on modification-time
proximity, using the Google Drive API via a service account.

**Requires setup before it runs anywhere else:**
- A Google Cloud service account with a downloaded `credentials.json` key
- That service account's email shared as "Editor" on the target Drive folder
- `pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib`
- The `FOLDER_ID` constant near the top is hardcoded to one of your Drive
  folders — anyone reusing this needs to swap that for their own

The `_Dry` / `_Live` split is a deliberate dry-run-first safety pattern
(`DRY_RUN = True` by default in the base script) — worth keeping if you
publish this, and worth calling out in a README as a good practice, not
just a leftover file.

## Publishing note

Because this depends on a real Google Cloud project + credentials, it's
more of a "here's a utility I built" portfolio piece than something
someone else can clone and run in five minutes. If you publish it,
say so explicitly in its README (setup required, not plug-and-play) and
never commit an actual `credentials.json` — add it to `.gitignore`.
