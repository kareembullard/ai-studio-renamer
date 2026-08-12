# AI Studio Renamer

Pairs a "braindump" voice memo with whatever file showed up right after it in a Google Drive folder, and renames that file to match — so a quick voice note and the AI Studio output it triggered end up sitting next to each other with matching names.

## Web app (recommended)

**Live:** [https://kareembullard.github.io/ai-studio-renamer/](https://kareembullard.github.io/ai-studio-renamer/)

A single-page app (`index.html`) that replaces the old service-account setup with **your own Google sign-in**:

1. You sign in with your Google account (OAuth, in-browser — nothing is sent to any server of mine).
2. You pick a folder via Google's own folder picker — no hardcoded folder ID, works on any folder you own.
3. It scans the folder, shows a **dry-run preview** of proposed renames (audio file → matched file → new name), and only touches anything once you click "Apply Renames".

This app makes real network calls to Google (unlike the fully offline demo apps in this GitHub account) — that's inherent to talking to Drive. Nothing is stored anywhere except your OAuth Client ID / API Key and a few local conveniences, all saved in your own browser's `localStorage`:

- **Remembered last folder** — a "Use last folder" button skips re-opening the picker on repeat visits
- **Configurable match window** — the 10-minute pairing threshold is now a setting instead of a hardcoded constant
- **Rename history with per-file undo** — every applied rename is logged locally; each entry gets its own "Undo" button that renames the file straight back to what it was called before

**One-time setup** (personal tool — the app itself walks you through this under "Where do I get a Client ID and API Key?"):
- A Google Cloud project with the Drive API and Picker API enabled
- An OAuth consent screen in **Testing** mode with yourself added as a test user (skips Google's app-verification process entirely — appropriate for a single-user tool)
- An OAuth Client ID (Web application type) and an API key

## Matching rule

A file gets renamed when, in modified-time order:
1. A file is a "braindump" audio file (filename ends in `.m4a` and contains "braindump", case-insensitive)
2. The very next file (by modified time) is **not** itself audio
3. That next file was modified within the match window of the audio file (**10 minutes** by default — adjustable in step 1's settings)

The matched file is renamed to the audio file's name (minus the `.m4a` extension).

## CLI scripts (legacy, still here)

`AI_Studio_Renamer.py` / `_Dry.py` / `_Live.py` — the original command-line version, using a Google Cloud **service account** instead of OAuth. Still functional, but requires:
- `pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib`
- A service account with a downloaded `credentials.json` (never commit this — it's in `.gitignore`)
- That service account's email shared as "Editor" on the target Drive folder
- Editing the `FOLDER_ID` constant near the top of the script to point at your folder

The `_Dry` / `_Live` split is a deliberate dry-run-first safety pattern, same idea as the web app's preview-before-apply step.

The web app is the easier path for day-to-day use — no credentials file to manage, and no hardcoded folder ID to swap every time you want to point it somewhere else.
