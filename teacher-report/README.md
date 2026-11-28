# Teacher report (stretch)

Turns the turn log into one page, with one card per child:

- turns spoken, average words per sentence, hesitations, corrections given
- "said → corrected" examples
- target phrases used
- one "Practise next" line

![Teacher report](../docs/teacher-report.png)

## Run

Python 3.9 or newer, standard library only.

```bash
python3 teacher-report/report.py
```

Then open `teacher-report/report.html` in a browser. It is one self-contained file with no external assets.

- By default it reads the live log at `mcp-server/data/turns.jsonl`.
- If that file is missing or empty, it falls back to `sample_turns.jsonl` (3 children in the pretend-shop scene).
- To read another file: `python3 teacher-report/report.py path/to/turns.jsonl`.

## "Practise next" rules

The first rule that matches wins:

1. Hesitated in 30% or more of turns → starting a sentence alone.
2. A correction added a plural "s" → plurals.
3. Fewer than 3.5 words per sentence → longer sentences.
4. Any other correction → repeat the corrected sentence.
5. Never used "please" or "thank you" → polite words.
6. Otherwise → ready for a new scene.

Words per sentence counts each turn as one sentence and leaves out fillers such as "um".
