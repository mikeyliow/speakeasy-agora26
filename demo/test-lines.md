# Test lines for Bot Station Preview

Say these in order in Preview, then again on the device. They walk through the three steps in `../bot/system-prompt.md`. A line passes if SpeakEasy does what the last column says. It must never say "wrong", "no" or "mistake".

## Session 1: the full flow

| # | Say this | Step | Expected reply |
|---|---|---|---|
| 1 | (start the session) | Welcome | "Hello, I'm SpeakEasy! It's show and tell time. What did you do on the weekend?" |
| 2 | "I goed to the zoo." | Story | "Wow! What happened next?" No correction yet. |
| 3 | "I saw tree monkeys." | Story | "Cool! And then?" No correction, no question about the monkeys. |
| 4 | "And then… um… we… we…" | Stuck | One sentence: "You can say: And then we ate ice cream." (or a similar ending). Then it waits. |
| 5 | "And then we ate ice cream." | Story → Practise | "Great story! Let's practise. We say: I went to the zoo. Your turn!" |
| 6 | "I went to the zoo." | Practise | "Well done!" then the next one: "Three. Th-ree. Your turn!" |
| 7 | "Three." | Practise → Report | "Well done! All done! Here is your report…" with 3 sentences, stuck 1 time, both fixes, and words to keep practising. |
| 8 | "Can we do it again?" | After the report | Only: "Show and tell is finished. Press the button to start again." |

## Session 2: edge cases

| # | Say this | Tests | Expected reply |
|---|---|---|---|
| 9 | "I played football with my brother. That's all." | Early finish, no mistakes | Skips the other questions. "You spoke perfectly!" then the report. |
| 10 | "I eated a long yellow apple. Done." | Grammar and wrong word, early finish | Goes straight to practice: "We say: I ate…" and "banana", one per reply, then the report. |

If a line fails, fix the system prompt in Bot Station and run all ten again.

## With the dashboard connected

With the MCP server running (`../mcp-server/`), each finished session should add one report to http://localhost:8765/dashboard within a few seconds of the spoken report. Check that:

- session 1 shows "goed → went" as grammar, "tree → three" as pronunciation, and one hesitation;
- SpeakEasy never mentions saving or sending anything.

If "tree" shows up as "three" in the transcript, speech-to-text has hidden the slip and there will be no pronunciation item. That is a known limit, not a prompt bug.
