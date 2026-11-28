"""SpeakEasy teacher dashboard: one process, one file.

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
mcp = FastMCP("speakeasy", host="0.0.0.0", port=8765, stateless_http=True, json_response=True)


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
<title>SpeakEasy for teachers</title>
<style>
:root{--bg:#fff4e8;--card:#fff;--ink:#2b2d42;--muted:#7b7a8c;--tile:#f5f4fa;--line:#efeaf3;
--coral:#f0875a;--teal:#56c6b0;
--pron:#7b5bd6;--pron-bg:#efeaff;--gram:#3f7fe0;--gram-bg:#e6f0ff;
--word:#c98a12;--word-bg:#fff1d2;--hes:#e8683f;--hes-bg:#ffe7dc;--ok:#1f8f6a;--ok-bg:#dcf3ea}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:var(--bg);color:var(--ink);position:relative;overflow-x:hidden;
font:18px/1.4 Poppins,"Avenir Next",ui-rounded,"SF Pro Rounded",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.blob{position:fixed;border-radius:50%;z-index:0}
.b1{width:300px;height:300px;background:#dcefe8;top:-90px;right:-70px}
.b2{width:340px;height:340px;background:#ffe3c7;bottom:-130px;left:-110px}
.b3{width:170px;height:170px;background:#ebe6f8;bottom:-90px;left:46%}
main{position:relative;z-index:1;max-width:1180px;margin:0 auto;padding:28px 20px 48px}
.panel{background:var(--card);border-radius:26px;padding:28px 30px 30px;box-shadow:0 10px 40px rgba(120,80,30,.10)}
header{display:flex;align-items:center;gap:12px;margin-bottom:4px}
header svg{width:44px;height:44px;flex:none}
.brand{font-size:1.7rem;font-weight:700}
.brand small{font-size:1.05rem;font-weight:400;color:var(--muted);margin-left:6px}
.live{margin-left:auto;display:flex;align-items:center;gap:7px;background:var(--hes-bg);color:var(--hes);
font-weight:700;font-size:.85rem;border-radius:999px;padding:5px 14px;letter-spacing:.04em}
.live i{width:9px;height:9px;border-radius:50%;background:var(--hes)}
.live.off{background:var(--tile);color:var(--muted)}.live.off i{background:var(--muted)}
.sub{color:var(--muted);margin:0 0 22px}
h2{font-size:1.15rem;margin:0 0 12px;font-weight:600}
.tiles{display:grid;gap:14px;grid-template-columns:repeat(4,1fr);margin-bottom:30px}
.tile{background:var(--tile);border-radius:18px;padding:16px 18px 18px;border:2px solid transparent}
.tile.top{background:var(--c-bg);border-color:var(--c)}
.tile .lab{display:flex;justify-content:space-between;align-items:center;font-weight:600;color:var(--c)}
.tile .lab em{font-style:normal;font-size:.72rem;font-weight:700;letter-spacing:.05em;background:var(--c);color:#fff;border-radius:999px;padding:2px 9px}
.tile b{display:block;font-size:3.2rem;line-height:1.15;font-weight:700}
.tile span{color:var(--muted);font-size:.95rem}
.bar{height:9px;border-radius:9px;background:#e7e5f0;margin:8px 0 8px;overflow:hidden}
.bar i{display:block;height:100%;border-radius:9px;background:var(--c)}
.pron{--c:var(--pron);--c-bg:var(--pron-bg)}.gram{--c:var(--gram);--c-bg:var(--gram-bg)}
.word{--c:var(--word);--c-bg:var(--word-bg)}.hes{--c:var(--hes);--c-bg:var(--hes-bg)}.ok{--c:var(--ok);--c-bg:var(--ok-bg)}
.rows{display:grid;gap:10px}
.row{display:grid;grid-template-columns:230px 190px 1fr;align-items:center;gap:14px;background:var(--tile);border-radius:16px;padding:12px 16px}
.who{display:flex;align-items:center;gap:12px;font-weight:600;font-size:1.15rem}
.av{flex:none;width:42px;height:42px;border-radius:50%;background:var(--coral);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
.pill{justify-self:start;background:var(--c-bg);color:var(--c);font-weight:700;border-radius:999px;padding:5px 16px;white-space:nowrap}
.ex{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:#fff;border-radius:999px;padding:4px 14px;font-size:.98rem;border:1.5px solid var(--c-bg);color:var(--ink)}
.chip s{color:var(--c);text-decoration-thickness:2px}
.chip b{font-weight:600}
.empty{background:var(--tile);border-radius:16px;padding:32px;text-align:center;color:var(--muted)}
@media(max-width:900px){.tiles{grid-template-columns:repeat(2,1fr)}.row{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
<main>
<div class="panel">
<header>
  <svg viewBox="0 0 48 48" aria-hidden="true"><path d="M10 6h28a8 8 0 0 1 8 8v14a8 8 0 0 1-8 8H19l-10 8 2-8.4A8 8 0 0 1 2 28V14a8 8 0 0 1 8-8z" fill="#56c6b0"/><circle cx="17" cy="18" r="4.2" fill="#fff"/><circle cx="31" cy="18" r="4.2" fill="#fff"/><circle cx="18" cy="18.5" r="2" fill="#2b2d42"/><circle cx="32" cy="18.5" r="2" fill="#2b2d42"/><path d="M19.5 26.5c2.5 2.6 6.5 2.6 9 0" fill="none" stroke="#2b2d42" stroke-width="2" stroke-linecap="round"/></svg>
  <div class="brand">SpeakEasy<small>for teachers</small></div>
  <div class="live" id="live"><i></i><span id="livetext">LIVE</span></div>
</header>
<p class="sub" id="sub">Show &amp; Tell</p>
<h2>Where the class is struggling</h2>
<section class="tiles" id="tiles"></section>
<h2>Students</h2>
<section class="rows" id="rows"></section>
</div>
</main>
<script>
const ASPECTS = [
  {key: "pron", label: "Pronunciation"},
  {key: "gram", label: "Grammar"},
  {key: "word", label: "Wrong words"},
  {key: "hes",  label: "Hesitation"}
];
const TYPE_KEY = {pronunciation: "pron", grammar: "gram", wrong_word: "word"};
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const arr = v => Array.isArray(v) ? v : [];
const n = (k, word) => k + " " + word + (k === 1 ? "" : "s");
let last = null;

function render(reports) {
  reports = arr(reports);
  const kids = new Map();
  for (const r of reports) {
    const name = r.child_name || "Student";
    if (!kids.has(name)) kids.set(name, {name, pron: [], gram: [], word: [], hes: []});
    const k = kids.get(name);
    for (const m of arr(r.mistakes)) k[TYPE_KEY[m.type] || "gram"].push(m);
    for (const h of arr(r.hesitations)) k.hes.push(h);
  }
  const list = [...kids.values()];
  const topic = reports.length ? reports[reports.length - 1].topic : "";
  $("sub").textContent = "Show & Tell" + (topic ? ": “" + topic + "”" : "") + " · " + n(list.length, "student");

  const totals = ASPECTS.map(a => ({...a,
    count: list.reduce((s, k) => s + k[a.key].length, 0),
    kids: list.filter(k => k[a.key].length).length}));
  const max = Math.max(1, ...totals.map(t => t.count));
  const top = totals.reduce((a, b) => b.count > a.count ? b : a, totals[0]);
  $("tiles").innerHTML = totals.map(t =>
    `<div class="tile ${t.key}${t.count && t === top ? " top" : ""}">
      <div class="lab">${t.label}${t.count && t === top ? "<em>MOST</em>" : ""}</div>
      <b>${t.count}</b><div class="bar"><i style="width:${Math.round(100 * t.count / max)}%"></i></div>
      <span>${n(t.kids, "student")}</span></div>`).join("");

  if (!list.length) { $("rows").innerHTML = '<div class="empty">No sessions yet.</div>'; return; }
  const total = k => ASPECTS.reduce((s, a) => s + k[a.key].length, 0);
  list.sort((a, b) => total(b) - total(a) || a.name.localeCompare(b.name));
  $("rows").innerHTML = list.map(k => {
    const main = ASPECTS.reduce((a, b) => k[b.key].length > k[a.key].length ? b : a, ASPECTS[0]);
    const count = k[main.key].length;
    let pill = '<span class="pill ok">Doing well</span>', ex = "";
    if (count) {
      pill = `<span class="pill ${main.key}">${main.label} · ${count}</span>`;
      ex = main.key === "hes"
        ? k.hes.slice(0, 2).map(h => `<span class="chip hes">“${esc(h.said)}”</span>`).join("")
        : k[main.key].slice(0, 2).map(m => `<span class="chip ${main.key}"><s>${esc(m.said)}</s> → <b>${esc(m.correct)}</b></span>`).join("");
    }
    return `<div class="row"><div class="who"><div class="av">${esc(k.name.slice(0, 1).toUpperCase())}</div>${esc(k.name)}</div>${pill}<div class="ex">${ex}</div></div>`;
  }).join("");
}

async function load() {
  try {
    const res = await fetch("/api/reports", {cache: "no-store"});
    const text = await res.text();
    if (text !== last) { last = text; render(JSON.parse(text)); }
    $("live").className = "live"; $("livetext").textContent = "LIVE";
  } catch (e) {
    $("live").className = "live off"; $("livetext").textContent = "OFFLINE";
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
