# BatchBolo V2 verification (2026-12-27)

- 5 Python integration tests **passed**: actual localhost HTTP endpoints, mock API wire contracts, deterministic extraction fallback, saved-entry mass balance, 24% sample yield, rejected excessive output, invalid fruit mismatch, duplicate blocking, practice / real data separation, CSV and cross-origin refusal.
- Chromium end-to-end test **passed**: synthetic microphone → 16kHz PCM WAV → mocked Saaras/Sarvam extraction → mocked WAV readback → checked confirmation → persisted ledger → sample yield → CSV. Tested no horizontal overflow at 320, 390, 768 and 1280px. The fake microphone is a browser test fixture, **not** a real production recording.
- DOM integration test **passed**: manual and synthetic modes, form checkbox, dashboard refresh, mode-specific data, yield.
- The user's earlier real PowerShell chat call was successful. This V2 build's Saaras and Bulbul calls have **not** been tested with the user's real key, which remains in their possession. A local live test is needed before claiming voice integration in the submission.
- No credentials, real customer data, databases or recordings in the distribution. No paid services, no external deployment, no competition submission performed.
