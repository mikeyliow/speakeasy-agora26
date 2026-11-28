# PRD — Kids' speaking role-play buddy (demo)

## Problem
Children aged 4–6 are in the prime window for speech development, but in a class of 25–35 a teacher can't listen to and coach every child during speaking activities. Shy children speak least; mistakes go uncorrected; nobody tracks each child's progress.

## Target users
- **Child (user):** 4–6 years old (pre-school / Year 1), practising English (Malay/Mandarin later). Ages 2–3 out of scope: speech recognition is too unreliable at that age.
- **Teacher (operator):** runs a class role-play activity, wants to know who needs help.
- **Buyer:** schools, kindergartens, tuition centres.

## Concept
Every child holds their own device during a role-play scene (e.g. pretend shop, clinic, asking directions). Children talk to each other and to the character; the device:
1. **Listens** to its own child (close mic, hold-to-talk on the AI button).
2. **Supports hesitation:** after "um"/"ah"/a pause, offers ONE starter phrase ("You can say: I would like…").
3. **Corrects gently:** wrong word or grammar → repeats the sentence back correctly ("Oh, you want two *apples*!"). Never says "wrong".
4. **Keeps the scene going:** short questions, counting, colours, please/thank you; asks the child to repeat a full sentence sometimes.
5. **(Stretch) Logs speech data** per child: turns, words per sentence, hesitations, corrections, target phrases used → teacher summary.

## Collaboration principle
The device should make children talk *to each other*, not replace classmates: short replies (≤12 words), sends turns back to the child, praises attempts.

## Demo scope (must)
- One Mosaico running Agora firmware, paired to a Bot Station bot with the coaching prompt.
- Live scene: teammate plays a 5-year-old buying fruit; device corrects "two apple" → "two apples", helps after "um…", handles interruption.
- Device bulb + transcript view on screen.

## Stretch
- Second device = second character or second child.
- MCP tool logging each turn → simple teacher report page.
- Malay version of the prompt.

## Out of scope today
- Pronunciation scoring (needs phoneme-level audio analysis; STT hides it).
- Custom device screens, IMU/vibration (need firmware C changes).
- Storing audio.

## Success criteria (demo)
- Device replies within ~1–2 s, stays in role, corrects ≥1 error and supports ≥1 hesitation in a 60-second scene.
- Story is clear in a 2-minute video.

## Judging alignment
Physical AI 25% (child holds own device, hold-to-talk, one device per child) · Agora 15% (ConvoAI is the product) · Reliability 15% · Innovation 15% · Impact 15% (early speech, every child heard) · Demo 15%.

## Privacy
No audio stored. Transcripts per child only with parental consent (production). Designed with Malaysia PDPA in mind.
