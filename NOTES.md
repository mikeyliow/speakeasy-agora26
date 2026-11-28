# Build notes (28 Nov 2026)

## What was built

| Area | Files |
|---|---|
| Submission README | `README.md` |
| Architecture | `docs/architecture.md` (Mermaid), `docs/architecture.png` (rendered) |
| MCP server + live dashboard | `mcp-server/server.py` (tools `save_report` and `ping`, `/dashboard`, `/api/reports`), `requirements.txt`, `test_client.py`, `prompt-addition.md`, `README.md` |
| Sample data | `teacher-report/sample_reports.jsonl` (7 show-and-tell sessions, 7 children), `docs/teacher-dashboard.png` |
| Demo | `demo/script.md` (2:00, exact lines, shot list), `demo/test-lines.md` (10 lines) |
| Bot | `bot/system-prompt-malay.md`, `bot/scenes.md`, small additions to `bot/bot-config.md` |

Nothing outside `repo/` was touched. `sdkconfig.local` was not read.

The first version logged every turn (`log_turn`) and built a static page with `teacher-report/report.py`. That was replaced by one `save_report` call per session and the live dashboard, and the old script, its sample data and its output were removed (they are in git history).

## How it was verified

- **MCP tools:** started `server.py --reset --seed`, ran `test_client.py` (MCP SDK client over streamable HTTP). It listed exactly `ping` and `save_report`, got `ok` and `saved`, and a call with most arguments missing was also saved.
- **API:** `GET /api/reports` returned the seeded sessions plus the new test reports, each with a timestamp and `session_id`.
- **Dashboard:** `GET /dashboard` returned 200 (about 8 KB, no external URLs). Loaded it in headless Chrome and checked the screenshot: four struggle totals, one row per student, example chips.
- **Lenient input:** an unknown mistake type is saved as `grammar`, and `sentences_spoken` sent as text is converted to a number. A request with a tunnel-style `Host` header works.
- **Diagram:** re-rendered with `npx @mermaid-js/mermaid-cli`.
- **Links and secrets:** relative Markdown links resolve; no 32-character hex strings in tracked files.
- Server stopped and test data deleted afterwards.

## Deployment

- Deployed to Railway: https://speakeasy-agora26-production.up.railway.app (project `speakeasy-agora26`, workspace "mky's", one service, built from the root `Dockerfile`, started with `--seed`).
- Checked on the live URL: dashboard 200, seven seeded students from `/api/reports`, the video, and `ping` plus the tool list over `/mcp`. The "Add a demo session" button was clicked on the local copy only.
- The Railway CLI in this folder was resolving to an unrelated project (`heirlight`), so the deploy was run with `--new` into the personal workspace. Nothing in `heirlight` was touched.
- No persistent volume: reports saved on the live site are lost on restart. No login: anyone with the URL can read it and add sessions.
- The dashboard has a "How it works" tab with the flow, usage steps, a demo button and reference links. `docs/demo.mp4` (the team's 50-second demo, a real voice take with a teammate playing the child) is committed and served at `/demo.mp4`.

## Not verified

- **MCP server with Bot Station.** Only tested locally. Whether Bot Station accepts streamable HTTP (rather than SSE) is unconfirmed; the one-line fallback is in `mcp-server/README.md`.
- **Whether the agent really calls `save_report`** once at the end, with sensible values, and without mentioning it.
- **The 3-second refresh over time** was not watched in a real browser; the page loaded its data once in headless Chrome.
- **The Malay prompt and the extra topics** have not been run in Bot Station Preview. The Malay prompt is a translation of the three-step flow and needs a read by a Malay speaker.
- **The demo script and test lines** are written from the prompt, not from a recorded session. Timings are estimates.
- **The dashboard screenshot is sample data**, not a real session. The README says so.

## Assumptions and choices

- `mcp` is pinned below version 2 (`mcp>=1.30.0,<2`), because 2.x renamed FastMCP. Needs Python 3.10+; use `python3.12` for the venv.
- Every `save_report` argument has a default, so a sloppy call from the agent still saves something rather than failing mid-demo.
- The dashboard was simplified to two parts: class totals per struggle area, and one row per student with their main struggle. It counts every saved session, not only today's. Its look follows the team's demo video (cream background, teal logo, rounded tiles). Summaries, words practised and the session feed are still saved and in `/api/reports`, but no longer shown.
- Clicking a student opens their conversation history. This needed a new optional `transcript` argument on `save_report`; the agent has to send the conversation itself, because our server never sees the audio or Agora's live transcript. Whether the real agent sends it fully and accurately is untested.
- "Hesitation" counts the times the coach had to step in (um, repeats, stopping). It is not a stutter diagnosis.
- Added a `--reset` flag (not asked for) to clear the data for a clean demo start.
- `session_id` is 8 characters, generated by the server.
- The server binds to `0.0.0.0` and has no login: anyone with the tunnel URL can read the dashboard and add reports. Close the tunnel after the demo.
- The `pronunciation` mistake type depends on the agent noticing a slip in the transcript. Speech-to-text hides most of them, so the README still says there is no pronunciation scoring.
- `bot/system-prompt.md` is the team's three-step show-and-tell flow (story, practise, report). The README, `demo/`, `bot/bot-config.md`, `bot/scenes.md` and the Malay prompt were aligned to it. `PRD.md` and `CLAUDE.md` still describe the earlier pretend-shop role-play concept and were left as written.
- The product is now called SpeakEasy and the GitHub repo is `speakeasy-agora26`.

## What you still need to do

1. **Fill in the README:** the video link (Demo section) and the team names.
2. **Hook up Bot Station:** run `python server.py --reset` (or `--seed`), start `cloudflared tunnel --url http://localhost:8765`, paste `<tunnel>/mcp` into the bot's MCP field, and append `mcp-server/prompt-addition.md` to the prompt. Ask Agora staff about the transport if the tool does not show up.
3. **Run the ten lines in `demo/test-lines.md`** in Bot Station Preview and on the device, then finish a session and watch the dashboard.
4. **Record the video** using `demo/script.md`, 2:00 or less.
5. **Push** the new commits and **submit** at https://hackathon.convoai.club, track: Social Impact.
