# Demo script (video, 2:00 maximum)

Cast: **Narrator** (voice-over), **Child** (teammate playing a 5-year-old), **SpeakEasy** (the device).
SpeakEasy's lines follow `bot/system-prompt.md`. Most are fixed phrases, so they should match closely. Rehearse with `test-lines.md` first and re-record a take if SpeakEasy corrects during the story or skips a mistake in the practice.

## Script

| Time | Who | Line / action |
|---|---|---|
| 0:00 | Narrator | "Ages four to six are the window for speech. But one teacher can't listen to thirty children at once." |
| 0:09 | Narrator | "So every child gets their own speaking coach. This is SpeakEasy." |
| 0:15 | Child | (presses the orange AI button) |
| 0:17 | SpeakEasy | "Hello, I'm SpeakEasy! It's show and tell time. What did you do on the weekend?" |
| 0:23 | Child | "I goed to the zoo." |
| 0:26 | SpeakEasy | "Wow! What happened next?" |
| 0:29 | Child | "I saw tree monkeys." |
| 0:32 | SpeakEasy | "Cool! And then?" |
| 0:35 | Child | "And then… um… we… we…" |
| 0:39 | SpeakEasy | "You can say: And then we ate ice cream." |
| 0:43 | Child | "And then we ate ice cream." |
| 0:46 | SpeakEasy | "Great story! Let's practise. We say: I went to the zoo. Your turn!" |
| 0:52 | Child | "I went to the zoo." |
| 0:55 | SpeakEasy | "Well done! Three. Th-ree. Your turn!" |
| 1:00 | Child | "Three." |
| 1:02 | SpeakEasy | "Well done! All done! Here is your report. You told three sentences. You got stuck one time, and you finished it. We fixed: goed to went, tree to three. Keep practising: went, three. Great speaking today!" |
| 1:18 | Narrator | "It listens first, helps only when the child is stuck, and practises the mistakes at the end." |
| 1:25 | Narrator | "The moment the child finishes, the report lands on the teacher's dashboard." |
| 1:33 | Narrator | "It runs on Agora Conversational AI. The device streams the child's voice over Agora RTC, and the agent answers in about a second. Bot Station pairs one bot to a whole class of devices." |
| 1:46 | Narrator | "No audio is stored. Next: pronunciation scoring, Malay and Mandarin, and progress over weeks." |
| 1:55 | Narrator | "SpeakEasy. Every child heard." |
| 2:00 | | End |

## Shot list

| # | Time | Shot |
|---|---|---|
| 1 | 0:00–0:09 | Title card with the problem line (or a classroom photo). |
| 2 | 0:09–0:15 | Close-up: device in a hand, bulb on screen. |
| 3 | 0:15–0:35 | Over-the-shoulder: child presses the AI button and tells the story. Bulb turns green (listening), then orange (speaking). Caption: "Listens first. No interrupting." |
| 4 | 0:35–0:46 | Same framing, the stuck moment. Caption: "Stuck? It finishes the sentence with them." |
| 5 | 0:46–1:02 | Practice. Captions: "goed → went", then "tree → three". |
| 6 | 1:02–1:25 | The spoken report. Halfway through, tap the bulb to show the transcript on the device screen. |
| 7 | 1:25–1:33 | Screen recording: the live dashboard (http://localhost:8765/dashboard) with the new report appearing on the child's card. |
| 8 | 1:33–1:46 | Architecture diagram (`docs/architecture.png`), highlight Agora RTC and the Conversational AI agent. |
| 9 | 1:46–2:00 | Device close-up, then end card: SpeakEasy, team, "Track: Social Impact", "Built on Agora Conversational AI + ESP-Mosaico". |

## Recording notes

- Record the device audio close up. Keep the room quiet; the device speaker is small.
- Hold the device 15–20 cm from the mouth and speak a little slowly, like a child would.
- Film shots 3–6 in one take so the latency is real. Do not cut between a line and its reply.
- Say "tree" clearly. Speech-to-text may still write "three", and then SpeakEasy has nothing to practise for it. If that happens twice, swap the line for "we eat ice cream" (the fix becomes "we ate").
- Pause for a full second after "we… we…" so SpeakEasy steps in.
- For shot 7, start `python server.py --reset` before recording so the dashboard shows only the demo session. If the Bot Station link is not working, use `--seed` and say the data is a sample.
- Backup: if the venue Wi-Fi is bad, record the scene in Bot Station Preview on a laptop and say so in the caption.
