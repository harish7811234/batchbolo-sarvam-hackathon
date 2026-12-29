# BatchBolo — Voice to Inventory, Without the Typing

**Open Initiative | Sarvam Year-End Hackathon**

## 60-second pitch (read / adapt in your own voice)
“A real freeze-dried fruit business approached me to explore a labour-friendly inventory system that works around their existing Tally workflow. Their process takes raw fruit and produces chips or powder. A factory worker should not need to learn an enterprise accounting system just to record a weight.

BatchBolo starts where the work happens. A worker selects the movement and speaks a short update in Gujarati. Sarvam Saaras transcribes the audio; Sarvam 105B extracts a suggested batch, fruit, movement and weight. Bulbul can read the reviewed details aloud. The worker confirms the record; nothing is saved automatically. The supervisor sees raw input, output, waste, and the recorded production yield, and can export a structured CSV for Tally mapping.

Here is a simulated batch: 12.5 kg of mango in, 2.5 kg chips and 0.5 kg powder out. The dashboard calculates a 24% recorded yield. No invented productivity metrics, no black-box ‘AI stock adjustment,’ and no typing-heavy input.

This prototype is inspired by a real business request; the next step is a consented factory pilot to verify the workflow, terminology and Tally mapping. We are building a bridge from spoken shop-floor updates to auditable business records.”

## 60–90 second demo storyboard (record only real behavior)
- 0–8s: real business request + factory workflow, no client name unless explicitly authorized.
- 8–30s: Gujarati raw-intake voice recording → actual Sarvam transcription → field review → optional Bulbul readback → confirm.
- 30–48s: repeat for chips output, then show the dashboard calculation. Other entries may be pre-recorded **synthetic test data, labeled accurately**.
- 48–60s: open ledger/export CSV. Close: “Designed for Tally mapping, ready for client feedback.”
- Acknowledge prototype limits and any unverified API functionality. Never present mocked output as actual Sarvam.

## Claims to use only after the live smoke test
- Live speech-to-text: verified only when the recording visibly transcribes with actual API.
- Live extraction and speech readback: record actual UI evidence; fallback is explicitly labeled.
- Ledger, yield and export: proven by automated local tests on synthetic entries. Client deployment and measured savings: not claimed.
