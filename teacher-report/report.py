"""Build the teacher report: one card per child, from the turn log.

Usage:  python3 report.py [turns.jsonl]

With no argument it reads ../mcp-server/data/turns.jsonl (real data) and falls
back to sample_turns.jsonl. Writes report.html next to this file: one
self-contained page, no external assets. Standard library only.
"""

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
REAL = HERE.parent / "mcp-server" / "data" / "turns.jsonl"
SAMPLE = HERE / "sample_turns.jsonl"
OUT = HERE / "report.html"

FILLERS = {"um", "umm", "uh", "ah", "er", "erm", "hmm"}
POLITE = ("please", "thank you")


def load(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("child_id") == "test-child":  # rows written by mcp-server/test_client.py
            continue
        if row.get("child_id") and row.get("child_said") is not None:
            rows.append(row)
    return rows


def pick_source():
    if len(sys.argv) > 1:
        return Path(sys.argv[1]), "file"
    if REAL.exists() and load(REAL):
        return REAL, "live session data"
    return SAMPLE, "sample data"


def words(text):
    return [w for w in re.findall(r"[A-Za-z']+", text or "") if w.lower() not in FILLERS]


def is_plural_fix(said, fixed):
    a, b = [w.lower() for w in words(said)], [w.lower() for w in words(fixed)]
    return len(a) == len(b) and any(y in (x + "s", x + "es") for x, y in zip(a, b) if x != y)


def practise_next(s):
    """One suggestion per child, by simple rules. First match wins."""
    turns = s["turns"]
    if turns and s["hesitations"] / turns >= 0.3:
        return 'Starting a sentence alone. Model "I would like…" and let them finish it.'
    if any(is_plural_fix(a, b) for a, b in s["corrections"]):
        return 'Plurals: "one apple, two apples". Count objects together.'
    if s["avg_words"] < 3.5:
        return 'Longer sentences: build from one word to "I would like a banana, please."'
    if s["corrections"]:
        said, fixed = s["corrections"][0]
        return 'Repeat the corrected sentence together: "%s".' % fixed
    if not any(p in t.lower() for t in s["phrases"] for p in POLITE):
        return 'Polite words: "please" and "thank you".'
    return "Ready for a new scene. Try the clinic or ordering food."


def summarise(rows):
    children = {}
    for r in rows:
        s = children.setdefault(
            r["child_id"], {"turns": 0, "word_total": 0, "hesitations": 0, "corrections": [], "phrases": {}}
        )
        s["turns"] += 1
        s["word_total"] += len(words(r["child_said"]))
        if r.get("hesitation"):
            s["hesitations"] += 1
        if r.get("corrected_to"):
            s["corrections"].append((r["child_said"], r["corrected_to"]))
        phrase = r.get("target_phrase_used")
        if phrase:
            key = phrase.strip().lower()
            s["phrases"][key] = s["phrases"].get(key, 0) + 1
    for s in children.values():
        s["avg_words"] = s["word_total"] / s["turns"] if s["turns"] else 0.0
        s["next"] = practise_next(s)
    return children


CSS = """
:root{--bg:#fff8ef;--card:#fff;--ink:#2b2a33;--muted:#6f6b7a;--line:#f0e4d3;
--accent:#ff8a3d;--said:#b4442f;--fixed:#1f7a4d;--chip:#eaf6ef;--next:#fff1df}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1080px;margin:0 auto;padding:24px 16px 48px}
h1{margin:0 0 4px;font-size:1.7rem}
.sub{margin:0 0 20px;color:var(--muted)}
.grid{display:grid;gap:16px;align-items:start;grid-template-columns:repeat(auto-fit,minmax(290px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;
box-shadow:0 2px 10px rgba(120,80,20,.06)}
.who{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.avatar{width:44px;height:44px;border-radius:50%;background:var(--accent);color:#fff;
display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.2rem}
h2{margin:0;font-size:1.25rem}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:14px}
.stat{background:var(--bg);border-radius:12px;padding:10px 12px}
.stat b{display:block;font-size:1.5rem;line-height:1.2}
.stat span{color:var(--muted);font-size:.82rem}
h3{margin:14px 0 6px;font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
ul{list-style:none;margin:0;padding:0}
li.fix{padding:6px 0;border-bottom:1px dashed var(--line)}
li.fix:last-child{border-bottom:0}
.said{color:var(--said)}
.fixed{color:var(--fixed);font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{background:var(--chip);color:var(--fixed);border-radius:999px;padding:3px 10px;font-size:.9rem}
.none{color:var(--muted);font-size:.92rem}
.next{margin-top:16px;background:var(--next);border-left:4px solid var(--accent);
border-radius:10px;padding:10px 12px}
.next b{display:block;font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
footer{margin-top:24px;color:var(--muted);font-size:.85rem}
"""


def card(name, s):
    e = html.escape
    if s["corrections"]:
        fixes = "<ul>%s</ul>" % "".join(
            '<li class="fix"><span class="said">“%s”</span> → <span class="fixed">“%s”</span></li>' % (e(a), e(b))
            for a, b in s["corrections"][:4]
        )
    else:
        fixes = '<p class="none">No corrections needed.</p>'
    if s["phrases"]:
        chips = '<div class="chips">%s</div>' % "".join(
            '<span class="chip">%s%s</span>' % (e(p), " ×%d" % n if n > 1 else "")
            for p, n in sorted(s["phrases"].items(), key=lambda kv: (-kv[1], kv[0]))
        )
    else:
        chips = '<p class="none">None yet.</p>'
    stats = "".join(
        '<div class="stat"><b>%s</b><span>%s</span></div>' % (value, label)
        for value, label in (
            (s["turns"], "turns spoken"),
            ("%.1f" % s["avg_words"], "words per sentence"),
            (s["hesitations"], "hesitations"),
            (len(s["corrections"]), "corrections given"),
        )
    )
    return (
        '<section class="card"><div class="who"><div class="avatar">%s</div><h2>%s</h2></div>'
        '<div class="stats">%s</div><h3>Said → corrected</h3>%s<h3>Target phrases used</h3>%s'
        '<div class="next"><b>Practise next</b>%s</div></section>'
    ) % (e(name[:1].upper()), e(name), stats, fixes, chips, e(s["next"]))


def render(children, source_label, rows):
    day = (rows[0].get("ts") or "")[:10] if rows else ""
    cards = "".join(card(n, s) for n, s in sorted(children.items()))
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>Kawan Cakap: class speaking report</title><style>%s</style></head><body><main>"
        "<h1>Class speaking report</h1>"
        '<p class="sub">Pretend shop role-play · %s · %d children · %d turns · %s</p>'
        '<div class="grid">%s</div>'
        "<footer>Built from text transcripts only. No audio is recorded or stored. "
        "Words per sentence leaves out fillers such as “um”.</footer>"
        "</main></body></html>"
    ) % (CSS, html.escape(day), len(children), len(rows), html.escape(source_label), cards)


def main():
    source, label = pick_source()
    rows = load(source)
    if not rows:
        sys.exit("No turns found in %s" % source)
    children = summarise(rows)
    OUT.write_text(render(children, label, rows), encoding="utf-8")
    print("Read %d turns for %d children from %s" % (len(rows), len(children), source))
    for name, s in sorted(children.items()):
        print("  %-8s turns=%d avg_words=%.1f hesitations=%d corrections=%d | %s"
              % (name, s["turns"], s["avg_words"], s["hesitations"], len(s["corrections"]), s["next"]))
    print("Wrote %s (%d bytes)" % (OUT, OUT.stat().st_size))


if __name__ == "__main__":
    main()
