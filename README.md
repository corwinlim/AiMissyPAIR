# AI Missy (PAIR+)

<img src="web/pair-logo.png" alt="PAIR+ logo" width="48" height="48">

**AI Missy (PAIR+)** is an offline-first renal-care companion built for the
[OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16)
— **All I Want for Clawmas** track.

Caring for an elderly family member with chronic kidney disease means tracking
fluid intake every day across multiple caregivers. AI Missy turns a plain
browser into a guarded care log that **keeps working when the internet is
gone**: a local LLM parses "Log 200 ml water", a human confirms, and the record
persists in SQLite on the device.

> Synthetic demo data only. Not a medical device; no medical or nutrition advice.

## The safety boundary (the heart of the project)

Fluid observations can **only** enter the record through a confirmation-gated
pipeline:

```
text → local QVAC inference (Llama 3.2 1B, on-device)
     → envelope + original-text verification
     → human confirmation button
     → SQLite (replay-proof)
```

The OpenClaw agent and its CLI bridge (`missy_cli.py`) can read status, manage
reminders, and look up the (deliberately abstaining) food index — but there is
**no direct fluid-log path** for the agent, enforced and tested in
`tests/test_missy_cli.py`. Least privilege is enforced in the design, not
promised in prose.

## Meaningful OpenClaw use

- `skills/ai-missy-offline-care/SKILL.md` — OpenClaw workspace skill with an
  explicit refusal rule (agent never logs fluid; it points users to the web app)
- `missy_cli.py` — deterministic JSON CLI the agent calls via its exec tool
  (`status`, `reminders`, `add-reminder`, `ack`, `food`)
- Agent workflows stay stateful and multi-step while the medical record stays
  deterministic and human-gated

## Run it (Windows)

```powershell
# 1. Preflight (checks Node/Python/Vulkan)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\START_HERE_WINDOWS.ps1 -Phase Preflight

# 2. While online: install deps + preload the QVAC model
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\START_HERE_WINDOWS.ps1 -Phase PrepareOnline

# 3. Start the app
py server.py        # → http://127.0.0.1:8766
```

Then: type `Log 200 ml water` → **Ask local QVAC** → confirm → the total
persists after refresh. Try the banana food card (it honestly abstains) and
the 2-minute reminder (tab must stay open).

## Judge quick test (60 seconds)

```bash
# Agent-side, no GUI needed:
python missy_cli.py status          # synthetic 700/1000 mL summary
python missy_cli.py add-reminder --title "Drink water" --due-at "2026-12-18T15:00:00+08:00"
python missy_cli.py food --name banana   # INSUFFICIENT_DATA — no invented nutrients
python missy_cli.py log 200         # → error: no such subcommand (the boundary)
```

Full reproduction incl. the offline (adapters-down) proof:
`docs/JUDGE_REPRODUCE.md` and `docs/HANDS_ON_RUNBOOK.md`.

## Verified evidence

- 83/83 tests green (`python -m pytest tests/ -q`)
- Real QVAC HTTP E2E receipt: `HOST_OBSERVED_PASS` — no model mock; parse →
  confirm → 700→900 mL persisted, replay rejected, food abstention
- Offline inference smoke: `offline_inference_completed: true`

## Repository map

| Path | Role |
|---|---|
| `server.py` | Loopback-only HTTP server (token + origin guarded) |
| `core.py` | Safety engine: validation, SQLite, abstention |
| `web/` | Browser UI (mobile-first) |
| `missy_cli.py` + `skills/` | OpenClaw integration layer |
| `scripts/` | Windows offline gate, model preload, release audits |
| `tests/` | 83 tests: engine, HTTP, safety, CLI boundary, ship audits |
| `docs/` | Judge reproduce, video shotlist, prior-work disclosure |

## Honest limitations

No STT/TTS or OCR; no validated renal food database (the food index abstains
by design); no prediction, dosing, or diagnosis; reminders require the browser
tab to stay open; all patient values are synthetic; the 1,000 mL target is a
demo recording target, not medical guidance.

## Related work

The full Round-2 product (SOS escort center, eat-out traffic-light guide,
80/20 weekly ring, tag-gated care profiles) lives at
[github.com/freshcanibowl/ACE](https://github.com/freshcanibowl/ACE).
