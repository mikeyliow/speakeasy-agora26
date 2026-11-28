# Build notes (28 Nov 2026)

## What was built

| Area | Files |
|---|---|
| Submission README | `README.md` |
| Architecture | `docs/architecture.md` (Mermaid), `docs/architecture.png` (rendered) |
| MCP turn logger | `mcp-server/server.py`, `requirements.txt`, `test_client.py`, `prompt-addition.md`, `README.md` |
| Teacher report | `teacher-report/report.py`, `sample_turns.jsonl`, `report.html` (generated), `README.md`, `docs/teacher-report.png` |
| Demo | `demo/script.md` (2:00, exact lines, shot list), `demo/test-lines.md` (10 lines) |
| Bot | `bot/system-prompt-malay.md`, `bot/scenes.md`, small additions to `bot/bot-config.md` |
| Housekeeping | `.gitignore`, git repo initialised, one local commit |

Nothing outside `repo/` was touched. `sdkconfig.local` was not read.

## How it was verified

- **MCP server:** started `server.py`, ran `test_client.py` (MCP SDK client over streamable HTTP). It listed exactly one tool (`log_turn`), got `ok`, and found the new line with an ISO timestamp in `data/turns.jsonl`. A request with a tunnel-style `Host` header also returned 200. Server stopped afterwards and the test row was deleted.
- **Teacher report:** ran `python3 teacher-report/report.py` (system Python 3.9). It read 29 sample turns for 3 children and wrote `report.html` (about 5.5 KB). Opened it in headless Chrome and checked the screenshot.
- **Diagram:** rendered with `npx @mermaid-js/mermaid-cli` and checked the PNG by eye.
- **Links:** every relative Markdown link in the repo resolves to a file.
- **Secrets:** no 32-character hex strings anywhere in the repo. `.env.example` holds empty placeholders only.

## Not verified

- **MCP server with Bot Station.** Only tested locally. Whether Bot Station accepts streamable HTTP (rather than SSE) is unconfirmed; the fallback is one line and is in `mcp-server/README.md`.
- **Whether the agent calls `log_turn` reliably** and without delaying its reply, with the prompt addition.
- **The Malay prompt and the extra scenes** have not been run in Bot Station Preview. A Malay speaker should read the prompt once.
- **Demo script timings** are estimates. The coach's exact wording will vary.
- **The report screenshot is sample data**, not a real session. The README says so.

## Assumptions and choices

- The task said the deadline is 4:00 PM; `docs/hackathon.md` says submissions open 4:30–4:45 PM. Worked to the earlier time.
- `mcp` is pinned below version 2. The current release (2.3.0) renamed FastMCP to MCPServer; the task asked for FastMCP, so `requirements.txt` uses `mcp>=1.30.0,<2`. Needs Python 3.10+ (the Mac's default `python3` is 3.9; the venv here was made with `python3.12`).
- The server binds to `0.0.0.0` and runs stateless with JSON responses, so tunnels and simple clients work. It has no authentication: anyone with the tunnel URL can append rows. Fine for a demo; close the tunnel afterwards.
- `child_id` is set in the prompt addition, per bot. With one bot shared by many devices, every child would log under the same name. For the demo, use one bot per child, or accept one name.
- "Words per sentence" treats each turn as one sentence and leaves out fillers ("um", "ah").
- "Practise next" uses six simple rules, listed in `teacher-report/README.md`.
- `server.py` also accepts a `TURNS_FILE` environment variable (not asked for; handy for tests).
- `report.html` is committed so judges can open it without running anything.
- The diagram is vertical. A left-to-right layout was tried and was too wide to read.
- The product name "Kawan Cakap" is still the placeholder from `bot/bot-config.md`.

## What you still need to do

1. **Fill in the README:** the video link (Demo section) and the team names.
2. **Create the GitHub repo and push.** No remote was added:
   `git remote add origin <url>` then `git push -u origin main`.
3. **Run the ten lines in `demo/test-lines.md`** in Bot Station Preview and on the device. Fix the prompt if any fail.
4. **Optional, MCP logging:** start `server.py`, open a tunnel, paste `<tunnel-url>/mcp` into the bot's MCP field, add the lines from `mcp-server/prompt-addition.md`, then re-run `report.py` for a real report. Ask Agora staff about the transport first.
5. **Record the video** using `demo/script.md`, keep it at 2:00 or less.
6. **Submit** at https://hackathon.convoai.club, track: Social Impact.
