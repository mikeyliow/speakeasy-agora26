"""SpeakEasy teacher dashboard: one process, one file.

- MCP (streamable HTTP) at /mcp with two tools: save_report and ping.
- GET /dashboard     live teacher dashboard (self-contained HTML, refreshes every 3 s);
                     click a student to read their conversations
- GET /api/reports   every saved report as a JSON array
- GET /demo.mp4      the demo video shown on the "How it works" tab

The port comes from the PORT environment variable (default 8765).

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
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response

HERE = Path(__file__).parent
DATA_FILE = Path(os.environ.get("REPORTS_FILE", HERE / "data" / "reports.jsonl"))
SAMPLE_FILE = HERE.parent / "teacher-report" / "sample_reports.jsonl"
DEMO_VIDEO = HERE.parent / "docs" / "demo.mp4"
PORT = int(os.environ.get("PORT", "8765"))
MISTAKE_TYPES = ("grammar", "wrong_word", "pronunciation")
CHILD_SPEAKERS = ("child", "user", "student", "kid")
_lock = threading.Lock()

# host 0.0.0.0 so a tunnel (cloudflared / ngrok) can forward to it.
# stateless + JSON responses: the simplest shape for any MCP client to call.
mcp = FastMCP("speakeasy", host="0.0.0.0", port=PORT, stateless_http=True, json_response=True)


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


class Turn(BaseModel):
    speaker: str = Field(
        "child",
        description="Who spoke: child or coach",
        json_schema_extra={"enum": ["child", "coach"]},
    )
    text: str = Field("", description="What was said, word for word")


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
    transcript: list[Turn] = [],
) -> str:
    """Save the report for one finished speaking session. Call once, at the end.

    child_name: the child's name, or "Student" if unknown.
    topic: what the child talked about, e.g. "What did you do on the weekend?"
    sentences_spoken: how many sentences the child said.
    hesitations: each time the child got stuck, with the suggestion you gave.
    mistakes: each mistake, with its type, what the child said and the correct form.
    practised: the words or phrases you practised together.
    summary: one or two short sentences for the teacher.
    transcript: the whole conversation in order, one item per turn, with speaker "child" or "coach".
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
        "transcript": [
            {"speaker": "child" if t.speaker.strip().lower() in CHILD_SPEAKERS else "coach", "text": t.text.strip()}
            for t in transcript
            if t.text.strip()
        ],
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


@mcp.custom_route("/demo.mp4", methods=["GET"])
async def demo_video(request: Request) -> Response:
    if not DEMO_VIDEO.exists():
        return Response(status_code=404)
    return FileResponse(DEMO_VIDEO, media_type="video/mp4")


@mcp.custom_route("/", methods=["GET"])
async def home(request: Request) -> RedirectResponse:
    return RedirectResponse("/dashboard")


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
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M8 23v8l9-8z' fill='%2356c6b0'/%3E%3Crect x='2' y='3' width='28' height='22' rx='9' fill='%2356c6b0'/%3E%3Ccircle cx='11.5' cy='13' r='2.7' fill='%232b2d42'/%3E%3Ccircle cx='20.5' cy='13' r='2.7' fill='%232b2d42'/%3E%3Cpath d='M12.5 18.5q3.5 3 7 0' fill='none' stroke='%232b2d42' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E">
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
.tabs{margin-left:auto;display:flex;gap:6px;background:var(--tile);border-radius:999px;padding:4px}
.tabs a{padding:6px 16px;border-radius:999px;color:var(--muted);font-weight:600;text-decoration:none;font-size:.95rem}
.tabs a.on{background:#fff;color:var(--ink);box-shadow:0 1px 4px rgba(0,0,0,.08)}
.tabs a:focus-visible{outline:2px solid var(--teal)}
.flow{display:grid;grid-template-columns:repeat(5,1fr);gap:26px;margin-bottom:30px}
.step{position:relative;background:var(--tile);border-radius:16px;padding:14px 14px 16px}
.step:not(:last-child)::after{content:"→";position:absolute;right:-21px;top:50%;transform:translateY(-50%);color:var(--muted);font-size:1.2rem}
.step i{display:inline-flex;width:28px;height:28px;border-radius:50%;background:var(--teal);color:#fff;font-style:normal;font-weight:700;align-items:center;justify-content:center;margin-bottom:6px}
.step b{display:block}
.step span{color:var(--muted);font-size:.92rem}
.demo{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:22px;margin-bottom:30px;align-items:start}
.demo video{width:100%;border-radius:16px;background:#000;display:block}
.demo figcaption{color:var(--muted);font-size:.9rem;margin-top:6px}
.demo figure{margin:0}
.use{margin:0;padding-left:1.3em}
.use li{margin-bottom:8px}
.try{background:var(--tile);border-radius:16px;padding:16px;margin-top:14px}
.try code{background:#fff;border-radius:8px;padding:3px 8px;font-size:.92rem;word-break:break-all}
.btn{margin-top:10px;background:var(--coral);color:#fff;border:0;border-radius:999px;padding:9px 20px;font:inherit;font-weight:700;cursor:pointer}
.btn:hover,.btn:focus-visible{background:#e0703f;outline:none}
.btn:disabled{opacity:.6;cursor:default}
#trymsg{display:block;margin-top:8px;color:var(--ok);font-weight:600;min-height:1.4em}
.refs{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0;padding:0;list-style:none}
.refs a{display:block;background:var(--tile);border-radius:14px;padding:12px 14px;color:var(--ink);text-decoration:none;border:2px solid transparent}
.refs a:hover,.refs a:focus-visible{border-color:var(--teal);background:#fff;outline:none}
.refs b{display:block}
.refs span{color:var(--muted);font-size:.9rem}
.live{display:flex;align-items:center;gap:7px;background:var(--hes-bg);color:var(--hes);
font-weight:700;font-size:.85rem;border-radius:999px;padding:5px 14px;letter-spacing:.04em}
.live i{width:9px;height:9px;border-radius:50%;background:var(--hes)}
.live.off{background:var(--tile);color:var(--muted)}.live.off i{background:var(--muted)}
.sub{color:var(--muted);margin:0 0 22px}
h2{font-size:1.15rem;margin:0 0 12px;font-weight:600}
h3{font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:16px 0 8px;font-weight:600}
h3:first-child{margin-top:0}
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
.row{display:grid;grid-template-columns:230px 190px 1fr 24px;align-items:center;gap:14px;background:var(--tile);border-radius:16px;
padding:12px 16px;border:2px solid transparent;width:100%;text-align:left;font:inherit;color:inherit;cursor:pointer}
.row:hover,.row:focus-visible{border-color:var(--teal);background:#fff;outline:none}
.row .go{color:var(--muted);font-size:1.4rem;line-height:1}
.who{display:flex;align-items:center;gap:12px;font-weight:600;font-size:1.15rem}
.av{flex:none;width:42px;height:42px;border-radius:50%;background:var(--coral);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
.pill{justify-self:start;background:var(--c-bg);color:var(--c);font-weight:700;border-radius:999px;padding:5px 16px;white-space:nowrap}
.pill.sm{font-size:.9rem;padding:3px 12px;font-weight:600}
.ex{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:#fff;border-radius:999px;padding:4px 14px;font-size:.98rem;border:1.5px solid var(--c-bg);color:var(--ink)}
.chip s{color:var(--c);text-decoration-thickness:2px}
.chip b{font-weight:600}
.empty{background:var(--tile);border-radius:16px;padding:32px;text-align:center;color:var(--muted)}
.back{display:inline-block;margin:6px 0 16px;background:var(--tile);border:0;border-radius:999px;padding:7px 18px;font:inherit;font-weight:600;color:var(--ink);cursor:pointer}
.back:hover,.back:focus-visible{background:var(--ok-bg);outline:none}
.kid{display:flex;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:20px}
.kid .av{width:56px;height:56px;font-size:1.5rem}
.kid h1{margin:0 8px 0 0;font-size:1.8rem}
.sess{background:var(--tile);border-radius:20px;padding:18px 20px 20px;margin-bottom:16px}
.sess>.meta{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:var(--muted);margin-bottom:6px}
.sess>.sum{margin:0 0 16px;font-size:1.08rem}
.cols{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:20px}
.chat{background:#fff;border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:8px}
.msg{max-width:84%;border-radius:16px;padding:8px 14px}
.msg small{display:block;font-size:.72rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;opacity:.7}
.msg.coach{align-self:flex-start;background:var(--ok-bg);border-bottom-left-radius:4px}
.msg.child{align-self:flex-end;background:#ffe9d6;border-bottom-right-radius:4px}
.msg u{text-decoration:underline wavy var(--c);text-underline-offset:3px;background:var(--c-bg);border-radius:4px;padding:0 2px}
.msg mark{background:var(--hes-bg);color:var(--hes);border-radius:4px;padding:0 3px}
.side{background:#fff;border-radius:16px;padding:16px}
.stuck{margin:0;padding:0;list-style:none}
.stuck li{padding:5px 0;border-bottom:1px dashed var(--line)}
.stuck li:last-child{border-bottom:0}
.stuck span{color:var(--ok);font-weight:600}
.none{color:var(--muted);margin:0}
@media(max-width:900px){.flow{grid-template-columns:1fr}.step:not(:last-child)::after{content:"↓";right:50%;top:auto;bottom:-25px;transform:translateX(50%)}.demo{grid-template-columns:1fr}.refs{grid-template-columns:1fr}.tabs{margin-left:0}header{flex-wrap:wrap}.tiles{grid-template-columns:repeat(2,1fr)}.row{grid-template-columns:1fr 24px}.row .ex{grid-column:1}.cols{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
<main>
<div class="panel">
<header>
  <svg viewBox="0 0 48 48" aria-hidden="true"><path d="M10 6h28a8 8 0 0 1 8 8v14a8 8 0 0 1-8 8H19l-10 8 2-8.4A8 8 0 0 1 2 28V14a8 8 0 0 1 8-8z" fill="#56c6b0"/><circle cx="17" cy="18" r="4.2" fill="#fff"/><circle cx="31" cy="18" r="4.2" fill="#fff"/><circle cx="18" cy="18.5" r="2" fill="#2b2d42"/><circle cx="32" cy="18.5" r="2" fill="#2b2d42"/><path d="M19.5 26.5c2.5 2.6 6.5 2.6 9 0" fill="none" stroke="#2b2d42" stroke-width="2" stroke-linecap="round"/></svg>
  <div class="brand">SpeakEasy<small>for teachers</small></div>
  <nav class="tabs"><a href="#" id="tab-dash" class="on">Dashboard</a><a href="#how" id="tab-how">How it works</a></nav>
  <div class="live" id="live"><i></i><span id="livetext">LIVE</span></div>
</header>
<p class="sub" id="sub">Show &amp; Tell</p>
<div id="view"></div>
<div id="how" hidden>
<h2>The flow</h2>
<section class="flow">
  <div class="step"><i>1</i><b>Child tells a story</b><span>Show and tell, one device each</span></div>
  <div class="step"><i>2</i><b>ESP-Mosaico device</b><span>Mic, speaker, AI button</span></div>
  <div class="step"><i>3</i><b>Agora Conversational AI</b><span>Listens, helps, practises</span></div>
  <div class="step"><i>4</i><b>save_report</b><span>One MCP tool call per session</span></div>
  <div class="step"><i>5</i><b>This dashboard</b><span>Updates within 3 seconds</span></div>
</section>
<h2>How to use it</h2>
<section class="demo">
  <figure><video src="/demo.mp4" controls preload="metadata" playsinline></video>
    <figcaption>50-second demo. A teammate plays Adam, 5, in a real voice take.</figcaption></figure>
  <div>
    <ol class="use">
      <li>Give each child a device. They press the orange AI button.</li>
      <li>SpeakEasy asks the question and listens to the story without correcting.</li>
      <li>If the child gets stuck, it finishes the sentence with them.</li>
      <li>After the story it practises each mistake once, then tells the child their report.</li>
      <li>The report lands on the Dashboard tab. Click a student to read the conversation.</li>
    </ol>
    <div class="try">
      <b>Try it now</b><br>
      The agent connects to <code id="mcpurl">/mcp</code> and calls <code>save_report</code>.
      This button sends the same call with a made-up session.<br>
      <button class="btn" id="trybtn">Add a demo session</button>
      <span id="trymsg" role="status"></span>
    </div>
  </div>
</section>
<h2>References</h2>
<ul class="refs">
  <li><a href="https://github.com/mikeyliow/speakeasy-agora26" target="_blank" rel="noopener"><b>Source code</b><span>GitHub: prompt, server, docs</span></a></li>
  <li><a href="https://docs.agora.io/en/conversational-ai/overview/product-overview" target="_blank" rel="noopener"><b>Agora Conversational AI</b><span>The voice agent engine</span></a></li>
  <li><a href="https://botstation.agora.io" target="_blank" rel="noopener"><b>Agora Bot Station</b><span>Bot setup and device pairing</span></a></li>
  <li><a href="https://mosaico.ai" target="_blank" rel="noopener"><b>ESP-Mosaico</b><span>The ESP32-S31 device</span></a></li>
  <li><a href="https://modelcontextprotocol.io" target="_blank" rel="noopener"><b>Model Context Protocol</b><span>How the agent calls our tool</span></a></li>
  <li><a href="/api/reports" target="_blank" rel="noopener"><b>Raw data</b><span>Every saved report as JSON</span></a></li>
</ul>
</div>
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
const rx = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const when = ts => { const d = new Date(ts); return isNaN(d) ? "" : d.toLocaleDateString([], {day: "numeric", month: "short"}) + " · " + d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"}); };
const selected = () => { const m = location.hash.match(/^#s=(.*)$/); return m ? decodeURIComponent(m[1]) : null; };
let data = [], lastText = null;

function group(reports) {
  const kids = new Map();
  for (const r of reports) {
    const name = r.child_name || "Student";
    if (!kids.has(name)) kids.set(name, {name, pron: [], gram: [], word: [], hes: [], sessions: []});
    const k = kids.get(name);
    k.sessions.push(r);
    for (const m of arr(r.mistakes)) k[TYPE_KEY[m.type] || "gram"].push(m);
    for (const h of arr(r.hesitations)) k.hes.push(h);
  }
  return [...kids.values()];
}

function fixChip(m) {
  const key = TYPE_KEY[m.type] || "gram";
  return `<span class="chip ${key}"><s>${esc(m.said)}</s> → <b>${esc(m.correct)}</b></span>`;
}

function overview(list, reports) {
  const totals = ASPECTS.map(a => ({...a,
    count: list.reduce((s, k) => s + k[a.key].length, 0),
    kids: list.filter(k => k[a.key].length).length}));
  const max = Math.max(1, ...totals.map(t => t.count));
  const top = totals.reduce((a, b) => b.count > a.count ? b : a, totals[0]);
  let html = '<h2>Where the class is struggling</h2><section class="tiles">' + totals.map(t =>
    `<div class="tile ${t.key}${t.count && t === top ? " top" : ""}">
      <div class="lab">${t.label}${t.count && t === top ? "<em>MOST</em>" : ""}</div>
      <b>${t.count}</b><div class="bar"><i style="width:${Math.round(100 * t.count / max)}%"></i></div>
      <span>${n(t.kids, "student")}</span></div>`).join("") + '</section><h2>Students</h2>';
  if (!list.length) return html + '<div class="empty">No sessions yet.</div>';
  const total = k => ASPECTS.reduce((s, a) => s + k[a.key].length, 0);
  list.sort((a, b) => total(b) - total(a) || a.name.localeCompare(b.name));
  return html + '<section class="rows">' + list.map(k => {
    const main = ASPECTS.reduce((a, b) => k[b.key].length > k[a.key].length ? b : a, ASPECTS[0]);
    const count = k[main.key].length;
    let pill = '<span class="pill ok">Doing well</span>', ex = "";
    if (count) {
      pill = `<span class="pill ${main.key}">${main.label} · ${count}</span>`;
      ex = main.key === "hes"
        ? k.hes.slice(0, 2).map(h => `<span class="chip hes">“${esc(h.said)}”</span>`).join("")
        : k[main.key].slice(0, 2).map(fixChip).join("");
    }
    return `<button class="row" data-name="${esc(k.name)}" aria-label="Open ${esc(k.name)}'s conversations"><div class="who"><div class="av">${esc(k.name.slice(0, 1).toUpperCase())}</div>${esc(k.name)}</div>${pill}<div class="ex">${ex}</div><span class="go" aria-hidden="true">›</span></button>`;
  }).join("") + '</section>';
}

function markChild(text, mistakes) {
  let out = esc(text);
  for (const m of mistakes) {
    if (!m.said) continue;
    out = out.replace(new RegExp(rx(esc(m.said)), "i"), x => `<u class="${TYPE_KEY[m.type] || "gram"}" title="${esc(m.correct)}">${x}</u>`);
  }
  return out.replace(/\b(u+m+|u+h+|a+h+|e+r+m*)\b(\.{3}|…)?/gi, x => `<mark>${x}</mark>`);
}

function session(r) {
  const mistakes = arr(r.mistakes), hes = arr(r.hesitations), words = arr(r.practised), turns = arr(r.transcript);
  const chat = turns.length ? turns.map(t => {
    const child = t.speaker === "child";
    return `<div class="msg ${child ? "child" : "coach"}"><small>${child ? esc(r.child_name || "Child") : "SpeakEasy"}</small>${child ? markChild(t.text, mistakes) : esc(t.text)}</div>`;
  }).join("") : '<p class="none">No conversation saved for this session.</p>';
  return `<article class="sess">
    <div class="meta"><span>${esc(r.topic || "Show & Tell")}</span><span>${when(r.ts)} · ${n(Number(r.sentences_spoken) || 0, "sentence")}</span></div>
    <p class="sum">${esc(r.summary)}</p>
    <div class="cols"><div class="chat">${chat}</div>
    <div class="side">
      <h3>Fixed together</h3>${mistakes.length ? '<div class="ex">' + mistakes.map(fixChip).join("") + "</div>" : '<p class="none">Nothing to fix.</p>'}
      <h3>Got stuck</h3>${hes.length ? '<ul class="stuck">' + hes.map(h => `<li>“${esc(h.said)}”<br><span>${esc(h.suggestion)}</span></li>`).join("") + "</ul>" : '<p class="none">Never.</p>'}
      <h3>Practised</h3>${words.length ? '<div class="ex">' + words.map(w => `<span class="chip ok">${esc(w)}</span>`).join("") + "</div>" : '<p class="none">Nothing yet.</p>'}
    </div></div></article>`;
}

function detail(k) {
  const sessions = k.sessions.slice().sort((a, b) => String(b.ts).localeCompare(String(a.ts)));
  const pills = ASPECTS.filter(a => k[a.key].length).map(a => `<span class="pill sm ${a.key}">${a.label} · ${k[a.key].length}</span>`).join("")
    || '<span class="pill sm ok">Doing well</span>';
  return `<button class="back" id="back">← All students</button>
    <div class="kid"><div class="av">${esc(k.name.slice(0, 1).toUpperCase())}</div><h1>${esc(k.name)}</h1>${pills}</div>
    <h2>${n(sessions.length, "conversation")}</h2>${sessions.map(session).join("")}`;
}

const DEMOS = [
  {child_name: "Daniel", sentences_spoken: 3,
   hesitations: [{said: "And then... um...", suggestion: "You can say: And then we flew a kite."}],
   mistakes: [{type: "grammar", said: "I runned", correct: "I ran"}, {type: "pronunciation", said: "wed kite", correct: "red kite"}],
   practised: ["I ran", "red"], summary: "Daniel told a lively story about the park. Practise \"ran\" and the \"r\" sound.",
   transcript: [["coach", "Hello, I'm SpeakEasy! It's show and tell time. What did you do on the weekend?"], ["child", "I runned to the park with my sister."],
     ["coach", "Wow! What happened next?"], ["child", "We had a wed kite."], ["coach", "Cool! And then?"], ["child", "And then... um..."],
     ["coach", "You can say: And then we flew a kite."], ["child", "And then we flew a kite."],
     ["coach", "Great story! Let's practise. We say: I ran to the park. Your turn!"], ["child", "I ran to the park."],
     ["coach", "Well done! Red. Rrr-ed. Your turn!"], ["child", "Red."],
     ["coach", "Well done! All done! Here is your report. You told three sentences. You got stuck one time, and you finished it. We fixed: runned to ran, wed to red. Keep practising: ran, red. Great speaking today!"]]},
  {child_name: "Hana", sentences_spoken: 3, hesitations: [],
   mistakes: [{type: "wrong_word", said: "foot gloves", correct: "socks"}],
   practised: ["socks"], summary: "Hana spoke clearly about shopping with her aunt. One word mix-up.",
   transcript: [["coach", "Hello, I'm SpeakEasy! It's show and tell time. What did you do on the weekend?"], ["child", "I went shopping with my aunty."],
     ["coach", "Wow! What happened next?"], ["child", "She bought me pink foot gloves."], ["coach", "Cool! And then?"], ["child", "Then we ate noodles."],
     ["coach", "Great story! Let's practise. We say: She bought me pink socks. Your turn!"], ["child", "She bought me pink socks."],
     ["coach", "Well done! All done! Here is your report. You told three sentences. You never got stuck. We fixed: foot gloves to socks. Keep practising: socks. Great speaking today!"]]}
];
let demoIndex = 0;
async function addDemo() {
  const d = DEMOS[demoIndex++ % DEMOS.length];
  const args = {...d, topic: "What did you do on the weekend?", transcript: d.transcript.map(([speaker, text]) => ({speaker, text}))};
  $("trybtn").disabled = true; $("trymsg").textContent = "Sending…";
  try {
    const res = await fetch("/mcp", {method: "POST",
      headers: {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
      body: JSON.stringify({jsonrpc: "2.0", id: Date.now(), method: "tools/call", params: {name: "save_report", arguments: args}})});
    const out = await res.json();
    if (out.error || (out.result && out.result.isError)) throw new Error("rejected");
    $("trymsg").textContent = "Saved a session for " + d.child_name + ". Open the Dashboard tab to see it.";
    load();
  } catch (e) {
    $("trymsg").textContent = "Could not save. Is the server running?";
  }
  $("trybtn").disabled = false;
}
$("trybtn").addEventListener("click", addDemo);
$("mcpurl").textContent = location.origin + "/mcp";

function render() {
  const how = location.hash === "#how";
  $("how").hidden = !how; $("view").hidden = how;
  $("tab-how").className = how ? "on" : ""; $("tab-dash").className = how ? "" : "on";
  const list = group(arr(data));
  const topic = data.length ? data[data.length - 1].topic : "";
  $("sub").textContent = "Show & Tell" + (topic ? ": “" + topic + "”" : "") + " · " + n(list.length, "student");
  const name = selected();
  const kid = name && list.find(k => k.name === name);
  $("view").innerHTML = kid ? detail(kid) : overview(list, data);
}

$("view").addEventListener("click", e => {
  const row = e.target.closest(".row");
  if (row) { location.hash = "s=" + encodeURIComponent(row.dataset.name); window.scrollTo(0, 0); }
  else if (e.target.closest("#back")) location.hash = "";
});
window.addEventListener("hashchange", render);

async function load() {
  try {
    const res = await fetch("/api/reports", {cache: "no-store"});
    const text = await res.text();
    if (text !== lastText) { lastText = text; data = JSON.parse(text); render(); }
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
    print(f"Dashboard: http://localhost:{PORT}/dashboard   MCP: http://localhost:{PORT}/mcp")
    mcp.run(transport="streamable-http")
