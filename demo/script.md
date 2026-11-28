# Demo script (video, 2:00 maximum)

Cast: **Narrator** (voice-over), **Child** (teammate playing a 5-year-old), **Kawan** (the device).
Kawan's lines below are what we expect. The wording can vary a little; the behaviour must not. Rehearse with `test-lines.md` first and re-record a take if Kawan misses a correction.

## Script

| Time | Who | Line / action |
|---|---|---|
| 0:00 | Narrator | "Ages four to six are the window for speech. But one teacher can't listen to thirty children at once." |
| 0:10 | Narrator | "So we gave every child their own speaking coach. This is Kawan Cakap." |
| 0:18 | Narrator | "Today the class is playing shop. Each child holds a device and talks." |
| 0:24 | Child | (presses the orange AI button) |
| 0:26 | Kawan | "Hi friend! Let's play shop. I'm the shopkeeper. What would you like to buy?" |
| 0:33 | Child | "I want two apple." |
| 0:36 | Kawan | "Oh, you want two apples! Here you go." |
| 0:41 | Narrator | "No 'wrong'. It just says the sentence back the right way." |
| 0:46 | Child | "Um… I… um…" |
| 0:50 | Kawan | "You can say: I would like…" |
| 0:54 | Child | "I would like a banana, please." |
| 0:58 | Kawan | "Great talking! One banana for you. Anything else?" |
| 1:03 | Narrator | "When a child gets stuck, it offers one starter phrase, then waits." |
| 1:08 | Kawan | (starts a longer reply) "That is one ringgit. Do you want…" |
| 1:10 | Child | (interrupts) "How much is it?" |
| 1:12 | Kawan | (stops, then) "It is one ringgit, please." |
| 1:16 | Child | "Thank you!" |
| 1:18 | Kawan | "You're welcome! Bye bye, friend!" |
| 1:22 | Narrator | "The moment a child finishes, the teacher's dashboard shows what they said, where they got stuck, and what to practise." |
| 1:32 | Narrator | "It runs on Agora Conversational AI. The device streams the child's voice over Agora RTC. The agent listens, coaches and answers in about a second. Bot Station pairs one bot to a whole class of devices." |
| 1:47 | Narrator | "No audio is stored. Next: pronunciation scoring, Malay and Mandarin, and progress over weeks." |
| 1:55 | Narrator | "Kawan Cakap. Every child heard." |
| 2:00 | | End |

## Shot list

| # | Time | Shot |
|---|---|---|
| 1 | 0:00–0:10 | Title card with the problem line (or a classroom photo). |
| 2 | 0:10–0:24 | Close-up: device in a hand, bulb on screen. Then a wide shot of the pretend shop with toy fruit. |
| 3 | 0:24–0:41 | Over-the-shoulder: child presses the AI button and speaks. Bulb turns green (listening), then orange (speaking). Caption: "two apple → two apples". |
| 4 | 0:41–1:03 | Same framing, hesitation beat. Caption: "One starter phrase". |
| 5 | 1:03–1:22 | Interruption beat. Caption: "Stops when the child talks". Then tap the bulb to show the transcript on the device screen (2 seconds). |
| 6 | 1:22–1:32 | Screen recording: the live dashboard (http://localhost:8765/dashboard), pause on one child's card. Best take: the report appearing right after the child says "That's all". |
| 7 | 1:32–1:47 | Architecture diagram (`docs/architecture.png`), highlight Agora RTC and the Conversational AI agent. |
| 8 | 1:47–2:00 | Device close-up, then end card: name, team, "Track: Social Impact", "Built on Agora Conversational AI + ESP-Mosaico". |

## Recording notes

- Record the device audio close up. Keep the room quiet; the device speaker is small.
- Hold the device 15–20 cm from the mouth and speak a little slowly, like a child would.
- Film shots 3–5 in one take so the latency is real. Do not cut between a line and its reply.
- To trigger the interruption, ask "How much is it?" as soon as Kawan starts a second sentence.
- Backup: if the venue Wi-Fi is bad, record the scene in Bot Station Preview on a laptop and say so in the caption.
