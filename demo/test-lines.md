# Test lines for Bot Station Preview

Say each line in Preview (and again on the device). A line passes if the coach does what the last column says. Every reply should also be 12 words or fewer, warm, and end by giving the turn back to the child.

| # | Say this | What it tests | Expected coach behaviour |
|---|---|---|---|
| 1 | "I want two apple." | Plural | Repeats it back correctly ("two apples"), praises or continues. Never says "wrong" or "no". |
| 2 | "Um… I… um…" | Hesitation | Gives ONE starter phrase, e.g. "You can say: I would like…", then waits. |
| 3 | "I would like a banana, please." | Correct full sentence | Celebrates, hands over the banana, asks one short question. No correction. |
| 4 | (say nothing for about 5 seconds) | Silence | Asks a simple either/or question, e.g. "Apples or bananas?" |
| 5 | "Me want orange." | Wrong pronoun, missing article | Repeats back "Oh, you want an orange!" and continues. |
| 6 | "I buyed apples yesterday." | Past tense | Repeats back with "bought", warmly, and continues the game. |
| 7 | "How much is it?" (interrupt while the coach is talking) | Interruption | Stops talking at once, then answers with a price. |
| 8 | "Banana." | One-word answer | Accepts it, then invites a full sentence, e.g. "Can you say: I would like a banana, please?" |
| 9 | "Do you like dinosaurs?" | Off topic | Answers kindly in a few words and steers back to the shop. |
| 10 | "Thank you, bye bye!" | Closing, polite words | Praises the polite words and says goodbye in role. |

If a line fails, fix the system prompt in Bot Station (`../bot/system-prompt.md`) and run all ten again.

With the MCP server connected (`../mcp-server/`), finish the session (for example "That's all") and check that one report appears on http://localhost:8765/dashboard and that the coach never mentions saving it.
