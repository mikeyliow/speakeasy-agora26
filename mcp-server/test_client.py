"""Calls log_turn on the running server with the MCP SDK client and checks the line was written.

Usage:  python test_client.py [url]      (default http://localhost:8765/mcp)
Start server.py first. Writes one row with child_id "test-child".
"""

import asyncio
import json
import os
import sys
import uuid
from pathlib import Path

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/mcp"
DATA_FILE = Path(os.environ.get("TURNS_FILE", Path(__file__).parent / "data" / "turns.jsonl"))


async def main() -> int:
    marker = f"I want two apple ({uuid.uuid4().hex[:8]})"
    async with streamablehttp_client(URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = [t.name for t in (await session.list_tools()).tools]
            print("tools:", tools)
            assert tools == ["log_turn"], f"expected exactly one tool, got {tools}"
            result = await session.call_tool(
                "log_turn",
                {
                    "child_id": "test-child",
                    "child_said": marker,
                    "corrected_to": "I want two apples",
                    "hesitation": False,
                    "target_phrase_used": None,
                },
            )
            text = result.content[0].text
            print("result:", text)
            assert not result.isError and text == "ok"

    last = json.loads(DATA_FILE.read_text(encoding="utf-8").strip().splitlines()[-1])
    print("last line:", last)
    assert last["child_said"] == marker and last["child_id"] == "test-child" and last["ts"]
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
