"""End-to-end check against a running server.py.

Calls ping and save_report with the MCP SDK client, then checks that
GET /api/reports contains the new report and GET /dashboard serves the page.

Usage:  python test_client.py [base_url]      (default http://localhost:8765)
Writes one report with child_name "Test Child". Clear it with: python server.py --reset
"""

import asyncio
import json
import sys
import urllib.request
import uuid

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765").rstrip("/")


def get(path: str) -> str:
    with urllib.request.urlopen(BASE + path, timeout=10) as res:
        assert res.status == 200, f"{path} returned {res.status}"
        return res.read().decode("utf-8")


async def main() -> int:
    marker = f"Test session {uuid.uuid4().hex[:8]}"
    async with streamablehttp_client(BASE + "/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = sorted(t.name for t in (await session.list_tools()).tools)
            print("tools:", tools)
            assert tools == ["ping", "save_report"], tools

            pong = await session.call_tool("ping", {})
            print("ping:", pong.content[0].text)
            assert pong.content[0].text == "ok"

            result = await session.call_tool(
                "save_report",
                {
                    "child_name": "Test Child",
                    "topic": "What did you do on the weekend?",
                    "sentences_spoken": 4,
                    "hesitations": [{"said": "Um... I...", "suggestion": "You can say: I went to..."}],
                    "mistakes": [
                        {"type": "grammar", "said": "I goed", "correct": "I went"},
                        {"type": "pronunciation", "said": "tree monkeys", "correct": "three monkeys"},
                    ],
                    "practised": ["I went", "three"],
                    "summary": marker,
                    "transcript": [
                        {"speaker": "coach", "text": "What did you do on the weekend?"},
                        {"speaker": "child", "text": "I goed to the zoo."},
                        {"speaker": "user", "text": "I saw tree monkeys."},
                    ],
                },
            )
            print("save_report:", result.content[0].text)
            assert not result.isError and result.content[0].text == "saved"

            # Every argument has a default, so a sparse call must also work.
            sparse = await session.call_tool("save_report", {"topic": "sparse call", "summary": marker})
            assert not sparse.isError and sparse.content[0].text == "saved"

    reports = json.loads(get("/api/reports"))
    mine = [r for r in reports if r.get("summary") == marker]
    assert len(mine) == 2, f"expected 2 new reports, found {len(mine)}"
    full = mine[0]
    print("api row:", json.dumps(full, ensure_ascii=False))
    assert full["child_name"] == "Test Child" and full["ts"] and full["session_id"]
    assert len(full["mistakes"]) == 2 and full["hesitations"][0]["suggestion"]
    assert [t["speaker"] for t in full["transcript"]] == ["coach", "child", "child"], full["transcript"]
    assert mine[1]["child_name"] == "Student" and mine[1]["mistakes"] == [] and mine[1]["transcript"] == []

    page = get("/dashboard")
    assert "for teachers" in page and "/api/reports" in page
    assert 'src="http' not in page and 'rel="stylesheet"' not in page and "@import" not in page, "dashboard must not load external assets"
    print("dashboard: %d bytes, no external assets" % len(page))
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
