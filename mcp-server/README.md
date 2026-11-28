# MCP server: per-child turn log (stretch)

A single-file MCP server (`server.py`). The Bot Station agent calls its one tool after each child turn, and the server appends a line to `data/turns.jsonl`. The teacher report (`../teacher-report/`) reads that file. Text only: no audio, no database.

## Tool

`log_turn(child_id, child_said, corrected_to=None, hesitation=False, target_phrase_used=None)` returns `"ok"`.

| Input | Meaning |
|---|---|
| `child_id` | Child's name or device label |
| `child_said` | What the child said |
| `corrected_to` | The corrected sentence, if the coach corrected something |
| `hesitation` | `true` if the child said "um"/"ah", paused or stopped mid-sentence |
| `target_phrase_used` | A target phrase the child used correctly, e.g. "I would like" |

Each line in `data/turns.jsonl` looks like this:

```json
{"ts": "2026-11-28T14:02:11+08:00", "child_id": "Aina", "child_said": "I want two apple", "corrected_to": "I want two apples", "hesitation": false, "target_phrase_used": null}
```

## Run

Needs Python 3.10 or newer.

```bash
cd mcp-server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

The server listens on `http://localhost:8765/mcp` (streamable HTTP).

Test it from a second terminal (writes one row with `child_id` "test-child"):

```bash
source .venv/bin/activate
python test_client.py
```

## Connect it to Bot Station

Bot Station needs a public HTTPS URL. Open a tunnel with either tool:

```bash
cloudflared tunnel --url http://localhost:8765
```

```bash
ngrok http 8765
```

1. Copy the public URL and add `/mcp` to the end, e.g. `https://example.trycloudflare.com/mcp`.
2. Paste it into the bot's **MCP server** field in Bot Station and save.
3. Append the lines in `prompt-addition.md` to the system prompt.
4. Talk to the bot in Preview, then check that `data/turns.jsonl` grows.

Not yet tested against Bot Station itself: confirm with Agora staff that it supports the streamable-HTTP transport. If it only supports SSE, change the last line of `server.py` to `mcp.run(transport="sse")` and use the `/sse` path.

`data/` is gitignored. Set `TURNS_FILE=/path/to/file.jsonl` to write somewhere else.
