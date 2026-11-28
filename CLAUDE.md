# Agent context — read before doing anything

## What this is
Hackathon demo (deadline 4:30 PM, 28 Nov 2026). Demo-level quality: working > polished. Read `PRD.md` first.

## Layout (parent folder `~/dev/agora-hackaathon-26/`)
- `repo/` — OUR project (this folder). Docs, bot config, optional small services.
- `mosaico-BotStation/` — device firmware (Agora MyBot assistant flow for ESP-Mosaico / ESP32-S31). **Do not modify** unless the user asks. Configure only via `sdkconfig.local`.
- Reference repos (read-only): `agent-studio-device-firmware/`, `agora-esp32-devkit/`, `mybot-esp32s31/` (Agora *translation* firmware — not used), `agent-samples/` (Agora ConvoAI backend + web clients), `esp-mosaico-bsp/` (board drivers: IMU, motor), `esp-mosaico-vibe/` (IDEA apps — not used; incompatible with Agora firmware), `xiaozhi-esp32/`.
- Earlier analysis: `../FEASIBILITY.md`, `../DEMO_PLAN.md`.

## Hard facts (verified from repos/docs)
- Flashing `mosaico-BotStation` REPLACES the Mosaico firmware (Vibe Mode/IDEAs stop). Recovery: https://mosaico.ai/en/firmware → Latest Official Firmware.
- Firmware flow: Wi-Fi → 6-digit pair code → claimed in Bot Station → Bot Station starts the conversation → device joins Agora RTC via WHIP. Signs WHIP JWT locally with App ID + App Certificate.
- Firmware build: macOS host, `python3 scripts/bootstrap.py --install-idf` (pinned ESP-IDF 7b9cc1ac…, several GB), `bash scripts/idf.sh --preview set-target esp32s31`, `bash scripts/idf.sh build`, `bash scripts/idf.sh -p <port> flash`.
- Device UI (fixed): bulb state (listening/thinking/speaking), latest transcript view, volume, brightness. AI button (GPIO7) start/stop. No custom screens without C changes.
- Bot Station bot config (no-code): name, persona, language, voice (TTS, voice clone), system prompt, welcome message, filler words, optional MCP server. No documented custom LLM URL or turn-detection setting (docs pages "coming soon").
- Speech-to-text normalises words, so **pronunciation errors are not detectable** in this stack. Scope = wrong words/grammar + hesitation support.
- Agora noise suppression strips non-speech sounds (coughs etc.).

## Rules
- Never commit secrets. App ID/Certificate live only in `../mosaico-BotStation/sdkconfig.local` (gitignored) and local `.env` files (gitignored). Use `.env.example` with placeholders.
- No recording/storage of children's audio. Transcripts only, for the demo.
- Keep it simple: no new frameworks. Prefer a single-file service if a server is needed.
- Ask the user before flashing, deleting, or changing firmware source.
