"""Kawan Cakap turn logger: a single-file MCP server.

Exposes one tool, log_turn, over streamable HTTP on port 8765 (path /mcp).
Each call appends one JSON line to data/turns.jsonl. Text only, no audio.

Run:  python server.py
"""

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DATA_FILE = Path(os.environ.get("TURNS_FILE", Path(__file__).parent / "data" / "turns.jsonl"))
_lock = threading.Lock()

# host 0.0.0.0 so a tunnel (cloudflared / ngrok) can forward to it.
# stateless + JSON responses: the simplest shape for any MCP client to call.
mcp = FastMCP(
    "kawan-cakap-log",
    host="0.0.0.0",
    port=8765,
    stateless_http=True,
    json_response=True,
)


@mcp.tool()
def log_turn(
    child_id: str,
    child_said: str,
    corrected_to: str | None = None,
    hesitation: bool = False,
    target_phrase_used: str | None = None,
) -> str:
    """Log one thing the child said. Call once after every child turn.

    child_id: the child's name or device label.
    child_said: what the child said, word for word.
    corrected_to: the corrected sentence, if you corrected a word or grammar.
    hesitation: true if the child said "um"/"ah", paused, or stopped mid-sentence.
    target_phrase_used: a target phrase the child used correctly, e.g. "I would like".
    """
    row = {
        "ts": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "child_id": child_id,
        "child_said": child_said,
        "corrected_to": corrected_to or None,
        "hesitation": bool(hesitation),
        "target_phrase_used": target_phrase_used or None,
    }
    with _lock:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with DATA_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return "ok"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
