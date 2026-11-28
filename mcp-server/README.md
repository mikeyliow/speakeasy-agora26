# MCP server and live teacher dashboard

One file, one process (`server.py`), on port 8765 (or `PORT` if set):

| Path | What it is |
|---|---|
| `/mcp` | MCP endpoint (streamable HTTP) that the Bot Station agent calls |
| `/dashboard` | Live teacher dashboard: where the class and each student are struggling. Click a student to read their conversations. Refreshes every 3 seconds |
| `/api/reports` | Every saved report, as a JSON array |
| `/demo.mp4` | The concept video shown on the dashboard's "How it works" tab |

When a child finishes a session, the agent calls `save_report` once. The server appends one line to `data/reports.jsonl`, and the dashboard shows it within 3 seconds. Text only: no audio, no database.

![Teacher dashboard with the sample data](../docs/teacher-dashboard.png)

![One student's conversation history](../docs/student-detail.png)

## Tools

`save_report(...)` returns `"saved"`. Every argument is optional, so a partial report is still saved.

| Argument | Type | Meaning |
|---|---|---|
| `child_name` | string, default "Student" | The child's name |
| `topic` | string | What the child talked about |
| `sentences_spoken` | integer | How many sentences the child said |
| `hesitations` | list of `{said, suggestion}` | Each time the child got stuck, and the starter phrase offered |
| `mistakes` | list of `{type, said, correct}` | `type` is `grammar`, `wrong_word` or `pronunciation` (anything else is saved as `grammar`) |
| `practised` | list of strings | Words or phrases practised |
| `summary` | string | One or two sentences for the teacher |
| `transcript` | list of `{speaker, text}` | The whole conversation in order. `speaker` is `child` or `coach` |

The server adds `ts` (timestamp) and a short `session_id` to each line.

`ping()` returns `"ok"`. Use it to test the connection.

## Run

Needs Python 3.10 or newer.

```bash
cd mcp-server
python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python server.py --seed
```

Then, in a second terminal:

```bash
cloudflared tunnel --url http://localhost:8765
```

- **MCP URL for Bot Station:** `<tunnel>/mcp`, for example `https://example.trycloudflare.com/mcp`. Paste it into the bot's MCP server field.
- **Dashboard:** http://localhost:8765/dashboard
- **Prompt:** append the text in `prompt-addition.md` to the bot's system prompt.

Flags:

- `--seed` loads the sample sessions from `../teacher-report/sample_reports.jsonl` (7 children, show-and-tell), stamped with today's time. It skips samples that are already loaded.
- `--reset` deletes `data/reports.jsonl` first. For a clean demo start: `python server.py --reset --seed`, or `--reset` alone for an empty dashboard.

## Deployed copy (Railway)

A copy runs at https://speakeasy-agora26-production.up.railway.app, built from the `Dockerfile` in the repo root and started with `--seed`.

- Dashboard: https://speakeasy-agora26-production.up.railway.app/dashboard
- MCP URL for Bot Station: `https://speakeasy-agora26-production.up.railway.app/mcp` (no tunnel needed)
- Storage is not persistent: every restart or redeploy goes back to the seven sample students.
- Redeploy after changes, from the repo root: `railway up`

## Test

With the server running:

```bash
source .venv/bin/activate && python test_client.py
```

It calls `ping` and `save_report` through a real MCP client, then checks `/api/reports` and `/dashboard`. It adds reports for "Test Child" and "Student"; restart with `--reset` to clear them.

## Notes

- Not yet tested against Bot Station itself. If it only supports SSE, change the last line of `server.py` to `mcp.run(transport="sse")` and use the `/sse` path.
- There is no login. Anyone with the tunnel URL can read the dashboard, including the children's conversation text, and add reports. Close the tunnel after the demo.
- The conversation history is whatever the agent sends in `transcript`. It is the agent's own recollection of the session, so it can differ slightly from what was really said, and a session saved without it shows "No conversation saved".
- `pronunciation` mistakes are the agent's judgement from the transcript (for example "tree" for "three"). Speech-to-text often hides them, so expect this type to be under-reported.
- `data/` is gitignored. Set `REPORTS_FILE=/path/to/file.jsonl` to write somewhere else.
