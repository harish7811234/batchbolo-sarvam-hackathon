# BatchBolo · બોલો, તપાસો, નોંધો
**A voice-first batch movement ledger for small freeze-dried fruit factories.**

## Why this exists
A real freeze-dried fruit business asked Harish to explore an inventory tool that's easy for workers and fits its current Tally-based stock-counting workflow. BatchBolo is a hackathon prototype inspired by that request, **not a deployed client system or a validated pilot**. It aims to turn short Gujarati floor updates into reviewed, traceable records for supervisors.

## Start (Windows, free)
1. Extract the whole ZIP into a **new folder**. Keep your older BatchBolo folder/data intact.
2. Close the older server if it's running (Ctrl+C in its terminal).
3. Double-click **START-BATCHBOLO.cmd**. Paste your existing Sarvam API key in the hidden PowerShell prompt, or press Enter without a key to use manual/practice mode.
4. Chrome opens at http://127.0.0.1:8000. If not, open it manually. No pip/npm install is needed for this app; it uses Python 3.10+ standard library.
5. Keep the terminal open. Ctrl+C stops the app; the launcher removes the key from its process environment.

Alternative: open PowerShell in the extracted folder, run:
```powershell
$key = Read-Host 'Sarvam API key' -AsSecureString
$env:SARVAM_API_KEY = [System.Net.NetworkCredential]::new('', $key).Password
py app.py --open
```
After stopping the server, run `Remove-Item Env:SARVAM_API_KEY; Remove-Variable key`. Never put the API key in a screenshot, Git commit, README or chat. No API key, databases or personal data are bundled.

## Workflow
- Select **Raw fruit**, **Chips**, **Powder** or **Waste**; choose Gujarati, Hindi or English.
- Record a short note. Replay, then explicitly tap Transcribe. Sarvam Saaras v4 transcribes the recording; Sarvam 105B Conversations extracts suggested fields. If extraction fails, a limited local parser provides suggestions.
- Review batch, fruit, movement and kg. Tap **Hear confirmation** for an optional Bulbul voice readback. Correct unclear values, explicitly confirm and save.
- Supervisor sees real movements and per-batch totals. CSV includes timestamp, batch, fruit, type, kg, source and mode. It's **CSV for manual Tally mapping**, not direct Tally integration.
- Real ledger and synthetic practice entries are isolated. Practice loads examples without contacting Sarvam. A duplicate audio fingerprint or duplicate synthetic example cannot be saved twice. A batch can't mix fruit types, and outputs + waste can't exceed recorded raw weight.
- All data is stored locally in `batchbolo-v2.sqlite3`. Audio and raw transcripts are not persisted by the app. Live voice/text goes to Sarvam for processing; use synthetic samples unless the client authorizes actual data. The app is localhost-only, not a production multi-user/security architecture.

## Live demonstration (synthetic factory data)
Use Real ledger and your valid key:
1. Raw: “બેચ BB-101, કાચી કેરી 12.5 કિલો આવી.”
2. Chips: “બેચ BB-101, કેરીની ચિપ્સ 2.5 કિલો તૈયાર.”
3. Powder: “બેચ BB-101, કેરીનો પાવડર 0.5 કિલો તૈયાર.”
4. Waste: “બેચ BB-101, કેરીનો કચરો 0.25 કિલો.”
5. Confirm each; output should total 3 kg, yield 24%, unallocated 9.25 kg. These are illustrative data, **not measured factory performance**. Unallocated mass may include moisture removal, work in progress or unrecorded waste; it is not verified loss.
6. Export CSV and open in a spreadsheet. If a voice model misses a number, correct it visibly: the important feature is human verification.

## Technical implementation
- Python standard-library HTTP server + local SQLite; static responsive HTML/JS.
- [Saaras v4 speech-to-text REST](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/rest-api)
- [Sarvam 105B Conversations chat API](https://docs.sarvam.ai/api/token-factory/chat-completions)
- [Bulbul v4 Flash speech REST](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/rest-api)
- Human-reviewed suggestions cannot write to the ledger until confirmed. Integer gram arithmetic avoids float accumulation. Server-side validation and transaction protect mass balance.
- Tests: `python -m unittest test_app -v` (no network calls or real key). Test cases include HTTP flow, arithmetic, demo isolation, duplicate prevention, invalid moves, request contracts, fallback and cross-origin rejection.
- Browser test `node test_browser.cjs` requires Node, Playwright and Chromium **only for development**. API adapters are mocked in browser tests. Live user verification of the full three-model flow is still needed.

## Next if the business wants a real pilot
Confirm its exact Tally stock-item/warehouse/units and vouchers before mapping CSV; add operator authentication, approved correction/reversal workflows, audit export, inventory dispatch, backups and role-based permissions. Measure entry time/errors against its present process with consent. Do not move real stock or promise savings before validation.

## Test environment
The browser test passed using the Chromium executable specified by CHROMIUM_PATH; the DOM check passed with the jsdom development package. Neither is needed for use. See TEST-REPORT.md.

## Hackathon demo
[Download the 85-second demonstration video](BatchBolo-Sarvam-Demo.mp4). Recorded in the real app using the separate offline practice ledger and a synthetic Gujarati audio sample (external TTS). Includes human review, all four movement types, computed 24% recorded yield and CSV export. No live Sarvam calls are shown; a separate live chat API smoke test succeeded, and app-level voice adapter contracts were tested with mocks. Five backend integration tests reran successfully on December 29.
