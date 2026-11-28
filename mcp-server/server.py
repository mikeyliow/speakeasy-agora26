"""Kawan Cakap teacher dashboard: one process, one file.

- MCP (streamable HTTP) at /mcp with two tools: save_report and ping.
- GET /dashboard     live teacher dashboard (self-contained HTML, refreshes every 3 s)
- GET /api/reports   every saved report as a JSON array

Each save_report call appends one JSON line to data/reports.jsonl. Text only, no audio.

Run:  python server.py [--seed] [--reset]
"""

import json
import os
import sys
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

HERE = Path(__file__).parent
DATA_FILE = Path(os.environ.get("REPORTS_FILE", HERE / "data" / "reports.jsonl"))
SAMPLE_FILE = HERE.parent / "teacher-report" / "sample_reports.jsonl"
MISTAKE_TYPES = ("grammar", "wrong_word", "pronunciation")
_lock = threading.Lock()

# host 0.0.0.0 so a tunnel (cloudflared / ngrok) can forward to it.
# stateless + JSON responses: the simplest shape for any MCP client to call.
mcp = FastMCP("kawan-cakap", host="0.0.0.0", port=8765, stateless_http=True, json_response=True)


class Hesitation(BaseModel):
    said: str = Field("", description="What the child said when they got stuck, e.g. 'Um... I...'")
    suggestion: str = Field("", description="The starter phrase you offered, e.g. 'You can say: I went to...'")


class Mistake(BaseModel):
    type: str = Field(
        "grammar",
        description="One of: grammar, wrong_word, pronunciation",
        json_schema_extra={"enum": list(MISTAKE_TYPES)},
    )
    said: str = Field("", description="The child's words, e.g. 'I goed'")
    correct: str = Field("", description="The correct form, e.g. 'I went'")


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def read_reports() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    rows = []
    for line in DATA_FILE.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows


def append_report(row: dict) -> None:
    with _lock:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with DATA_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


@mcp.tool()
def save_report(
    child_name: str = "Student",
    topic: str = "",
    sentences_spoken: int = 0,
    hesitations: list[Hesitation] = [],
    mistakes: list[Mistake] = [],
    practised: list[str] = [],
    summary: str = "",
) -> str:
    """Save the report for one finished speaking session. Call once, at the end.

    child_name: the child's name, or "Student" if unknown.
    topic: what the child talked about, e.g. "What did you do on the weekend?"
    sentences_spoken: how many sentences the child said.
    hesitations: each time the child got stuck, with the suggestion you gave.
    mistakes: each mistake, with its type, what the child said and the correct form.
    practised: the words or phrases you practised together.
    summary: one or two short sentences for the teacher.
    """
    row = {
        "ts": now_iso(),
        "session_id": uuid.uuid4().hex[:8],
        "child_name": child_name.strip() or "Student",
        "topic": topic.strip(),
        "sentences_spoken": max(0, int(sentences_spoken)),
        "hesitations": [h.model_dump() for h in hesitations],
        "mistakes": [
            {**m.model_dump(), "type": m.type if m.type in MISTAKE_TYPES else "grammar"} for m in mistakes
        ],
        "practised": [p for p in practised if p],
        "summary": summary.strip(),
    }
    append_report(row)
    return "saved"


@mcp.tool()
def ping() -> str:
    """Connection test. Returns "ok"."""
    return "ok"


@mcp.custom_route("/api/reports", methods=["GET"])
async def api_reports(request: Request) -> JSONResponse:
    return JSONResponse(read_reports(), headers={"Cache-Control": "no-store"})


@mcp.custom_route("/dashboard", methods=["GET"])
async def dashboard(request: Request) -> HTMLResponse:
    return HTMLResponse(DASHBOARD_HTML, headers={"Cache-Control": "no-store"})


def seed() -> int:
    """Load the sample sessions, stamped a few minutes apart ending now. Skips ones already loaded."""
    have = {r.get("session_id") for r in read_reports()}
    rows = [json.loads(l) for l in SAMPLE_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if r.get("session_id") not in have]
    start = datetime.now(timezone.utc).astimezone() - timedelta(minutes=4 * len(rows))
    for i, row in enumerate(rows):
        row["ts"] = (start + timedelta(minutes=4 * i)).isoformat(timespec="seconds")
        append_report(row)
    return len(rows)


DASHBOARD_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kawan Cakap: teacher dashboard</title>
<style>
:root{--bg:#fff8ef;--card:#fff;--ink:#26242e;--muted:#6a6675;--line:#efe2cf;--accent:#ff8a3d;
--g-bg:#e6f0ff;--g-ink:#12408a;--w-bg:#fff0d6;--w-ink:#7a4a00;--p-bg:#f3e8ff;--p-ink:#5a2a9c;
--h-bg:#e7f6ee;--h-ink:#17623f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:18px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1400px;margin:0 auto;padding:24px 20px 56px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:18px}
h1{margin:0;font-size:2rem}
.live{display:flex;align-items:center;gap:8px;color:var(--muted);font-size:1rem}
.dot{width:12px;height:12px;border-radius:50%;background:#2fa866}
.off .dot{background:#d0453a}
.stats{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));margin-bottom:28px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 18px;border-top:6px solid var(--accent)}
.stat b{display:block;font-size:2.6rem;line-height:1.1}
.stat span{color:var(--muted)}
.stat.grammar{border-top-color:var(--g-ink)}.stat.wrong_word{border-top-color:var(--w-ink)}
.stat.pronunciation{border-top-color:var(--p-ink)}.stat.stuck{border-top-color:var(--h-ink)}
h2{font-size:1.3rem;margin:0 0 12px}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));align-items:start;margin-bottom:32px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}
.who{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.avatar{flex:none;width:52px;height:52px;border-radius:50%;background:var(--accent);color:#fff;display:flex;
align-items:center;justify-content:center;font-weight:700;font-size:1.5rem}
.who h3{margin:0;font-size:1.5rem;line-height:1.2}
.who small{color:var(--muted);font-size:.95rem}
.summary{margin:0 0 6px;font-size:1.1rem}
h4{margin:16px 0 8px;font-size:.85rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{border-radius:999px;padding:5px 14px;font-size:1.05rem}
.chip i{font-style:normal;text-decoration:line-through;opacity:.75}
.chip b{font-weight:700}
.grammar{background:var(--g-bg);color:var(--g-ink)}
.wrong_word{background:var(--w-bg);color:var(--w-ink)}
.pronunciation{background:var(--p-bg);color:var(--p-ink)}
.word{background:var(--h-bg);color:var(--h-ink)}
.hes{margin:0;padding:0;list-style:none}
.hes li{padding:6px 0;border-bottom:1px dashed var(--line)}
.hes li:last-child{border-bottom:0}
.hes .tip{color:var(--h-ink);font-weight:600}
.none{color:var(--muted);margin:0}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:-4px 0 14px;font-size:.95rem}
.legend .chip{font-size:.95rem;padding:3px 12px}
.feed{list-style:none;margin:0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:18px}
.feed li{display:grid;grid-template-columns:90px 1fr;gap:6px 16px;padding:14px 20px;border-bottom:1px solid var(--line)}
.feed li:last-child{border-bottom:0}
.feed time{color:var(--muted);font-variant-numeric:tabular-nums}
.feed .meta{color:var(--muted);font-size:.95rem}
.empty{background:var(--card);border:2px dashed var(--line);border-radius:18px;padding:36px;text-align:center;color:var(--muted)}
@media(max-width:560px){body{font-size:16px}h1{font-size:1.5rem}.feed li{grid-template-columns:1fr}}
</style>
</head>
<body>
<main>
<header>
  <h1>Kawan Cakap · Teacher dashboard</h1>
  <div class="live" id="live"><span class="dot"></span><span id="livetext">Connecting…</span></div>
</header>
<section class="stats" id="stats"></section>
<h2>Children</h2>
<div class="legend">
  <span class="chip grammar">Grammar</span><span class="chip wrong_word">Wrong word</span>
  <span class="chip pronunciation">Pronunciation</span>
</div>
<section id="children"></section>
<h2>Session feed</h2>
<section id="feed"></section>
</main>
<script>
const TYPES = {grammar: "Grammar", wrong_word: "Wrong word", pronunciation: "Pronunciation"};
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const arr = v => Array.isArray(v) ? v : [];
const time = ts => { const d = new Date(ts); return isNaN(d) ? "" : d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"}); };
const isToday = ts => new Date(ts).toDateString() === new Date().toDateString();
const kind = t => TYPES[t] ? t : "grammar";
const n = (k, word) => k + " " + word + (k === 1 ? "" : "s");
let last = null;

function chips(mistakes) {
  if (!mistakes.length) return '<p class="none">No mistakes this time.</p>';
  return '<div class="chips">' + mistakes.map(m =>
    `<span class="chip ${kind(m.type)}" title="${TYPES[kind(m.type)]}"><i>${esc(m.said)}</i> → <b>${esc(m.correct)}</b></span>`).join("") + "</div>";
}

function render(reports) {
  reports = arr(reports).slice().sort((a, b) => String(b.ts).localeCompare(String(a.ts)));
  const today = reports.filter(r => isToday(r.ts));
  const count = t => today.reduce((n, r) => n + arr(r.mistakes).filter(m => kind(m.type) === t).length, 0);
  const hes = today.reduce((n, r) => n + arr(r.hesitations).length, 0);
  $("stats").innerHTML =
    `<div class="stat"><b>${today.length}</b><span>sessions today</span></div>` +
    Object.keys(TYPES).map(t => `<div class="stat ${t}"><b>${count(t)}</b><span>${TYPES[t].toLowerCase()} mistakes</span></div>`).join("") +
    `<div class="stat stuck"><b>${hes}</b><span>hesitations</span></div>`;

  if (!reports.length) {
    $("children").innerHTML = '<div class="empty">No sessions yet. Reports appear here as soon as a child finishes.</div>';
    $("feed").innerHTML = "";
    return;
  }

  const byChild = new Map();
  for (const r of reports) {
    const name = r.child_name || "Student";
    if (!byChild.has(name)) byChild.set(name, []);
    byChild.get(name).push(r);
  }
  $("children").innerHTML = '<div class="grid">' + [...byChild].map(([name, list]) => {
    const r = list[0];
    const h = arr(r.hesitations), p = arr(r.practised);
    return `<article class="card">
      <div class="who"><div class="avatar">${esc(name.slice(0, 1).toUpperCase())}</div>
        <div><h3>${esc(name)}</h3><small>${esc(r.topic || "Speaking practice")} · ${time(r.ts)} · ${list.length} session${list.length > 1 ? "s" : ""}</small></div></div>
      <p class="summary">${esc(r.summary || "No summary given.")}</p>
      <small class="none">${n(Number(r.sentences_spoken) || 0, "sentence")} spoken</small>
      <h4>Said → correct</h4>${chips(arr(r.mistakes))}
      <h4>Hesitations</h4>${h.length ? '<ul class="hes">' + h.map(x =>
        `<li>“${esc(x.said)}” <span class="tip">→ ${esc(x.suggestion)}</span></li>`).join("") + "</ul>" : '<p class="none">None.</p>'}
      <h4>Words practised</h4>${p.length ? '<div class="chips">' + p.map(w => `<span class="chip word">${esc(w)}</span>`).join("") + "</div>" : '<p class="none">None yet.</p>'}
    </article>`;
  }).join("") + "</div>";

  $("feed").innerHTML = '<ul class="feed">' + reports.map(r =>
    `<li><time>${time(r.ts)}</time><div><b>${esc(r.child_name || "Student")}</b> · ${esc(r.topic || "Speaking practice")}
      <div>${esc(r.summary)}</div>
      <div class="meta">${n(Number(r.sentences_spoken) || 0, "sentence")} · ${n(arr(r.mistakes).length, "mistake")} · ${n(arr(r.hesitations).length, "hesitation")}</div></div></li>`).join("") + "</ul>";
}

async function load() {
  try {
    const res = await fetch("/api/reports", {cache: "no-store"});
    const text = await res.text();
    if (text !== last) { last = text; render(JSON.parse(text)); }
    $("live").className = "live";
    $("livetext").textContent = "Live · updated " + new Date().toLocaleTimeString();
  } catch (e) {
    $("live").className = "live off";
    $("livetext").textContent = "Server not reachable";
  }
}
load();
setInterval(load, 3000);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    if "--reset" in sys.argv and DATA_FILE.exists():
        DATA_FILE.unlink()
        print("Cleared", DATA_FILE)
    if "--seed" in sys.argv:
        print("Seeded %d sample sessions" % seed())
    print("Dashboard: http://localhost:8765/dashboard   MCP: http://localhost:8765/mcp")
    mcp.run(transport="streamable-http")
