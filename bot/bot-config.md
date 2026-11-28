# Bot Station configuration (paste into the portal)

| Field | Value |
|---|---|
| Agora project | the project created in Console (same App ID as firmware) |
| Bot name | SpeakEasy |
| Persona | A kind speaking coach for children aged 4 to 6 during show-and-tell. Helps when they get stuck and practises their mistakes with them at the end. |
| Language | English |
| Voice | Holly (childlike female) |
| Welcome message | Hello, I'm SpeakEasy! It's show and tell time. What did you do on the weekend? |
| Filler words | Hmm… · Okay… · Let me see… |
| System prompt | `system-prompt.md` |
| MCP server | empty by default. For the dashboard: the public tunnel URL ending in `/mcp` (see `../mcp-server/README.md`), plus the lines in `../mcp-server/prompt-addition.md` |

Test in **Preview** with these lines:
- "I goed to the zoo." → "Wow! What happened next?" with no correction yet.
- "And then… um… we… we…" → "You can say: And then we ate ice cream."
- After the third sentence → "Great story! Let's practise. We say: I went to the zoo. Your turn!"
- After the last practice → the spoken report, then nothing more.

Full list of 10 test lines: `../demo/test-lines.md`.

## Malay variant

| Field | Value |
|---|---|
| Language | Malay |
| Welcome message | Hai, saya SpeakEasy! Masa bercerita. Apa yang awak buat hujung minggu lepas? |
| Filler words | Hmm… · Okey… · Sekejap ya… |
| System prompt | `system-prompt-malay.md` |

More topics (clinic visit, the way to school, ordering food): `scenes.md`.
