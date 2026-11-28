# Kawan Cakap: a speaking coach in every child's hand

**One line:** every child aged 4–6 holds their own AI coach during class role-play; it helps when they get stuck and gently fixes mistakes, so every child is heard.

Physical AI Hackathon Malaysia 2026 (Agora × Espressif) · **Track: Social Impact**

## Problem

- Ages 4–6 are the key window for speech development.
- In a class of 30, one teacher cannot listen to every child during speaking activities.
- Shy children speak the least, mistakes go uncorrected, and nobody tracks each child's progress.

## Solution

- **One device per child.** A palm-size ESP-Mosaico that listens only to its own child.
- **Role-play.** The class plays a scene such as a pretend shop. The device is the friendly shopkeeper, "Kawan".
- **Hesitation support.** When a child says "um" or goes quiet, it offers one starter phrase: "You can say: I would like…"
- **Gentle correction.** It never says "wrong". It repeats the sentence back correctly: "I want two apple" → "Oh, you want two apples!"
- **Teacher insights.** Each turn is logged as text, and a one-page report shows who spoke, who hesitated and what to practise next.

Replies are 12 words or fewer and always hand the turn back, so children keep talking to each other, not to a screen.

## Demo

Video (2 minutes): **[add video link here]**

Script and shot list: [demo/script.md](demo/script.md) · Test lines: [demo/test-lines.md](demo/test-lines.md)

## How it works

```mermaid
flowchart TD
    child(["Child, aged 4-6"])

    subgraph device["ESP-Mosaico (ESP32-S31) with mosaico-BotStation firmware"]
        mic["Microphone"]
        aec["Echo cancellation"]
        spk["Speaker"]
        screen["Screen: bulb state and latest transcript"]
    end

    subgraph agora["Agora"]
        rtc["Agora RTC channel"]
        subgraph agent["Agora Conversational AI agent"]
            asr["ASR: speech to text"]
            llm["LLM + coaching prompt"]
            tts["TTS: child-friendly voice"]
        end
        station["Bot Station: bot config, pairing, conversation start"]
    end

    subgraph stretch["Stretch: teacher insights (our code)"]
        mcp["mcp-server, tool log_turn"]
        data[("data/turns.jsonl")]
        report["teacher-report: report.html"]
    end

    child -->|speaks| mic
    mic --> aec
    aec -->|"WHIP / WebRTC"| rtc
    rtc --> asr
    asr --> llm
    llm --> tts
    tts -->|voice| rtc
    rtc -->|audio| spk
    rtc -->|transcript| screen
    spk -->|hears| child

    device <-->|"Device API (HTTPS): pair, start/stop"| station
    station -->|"starts agent, assigns channel"| agent

    llm -.->|"MCP tool call: log_turn"| mcp
    mcp -.-> data
    data -.-> report
```

1. The child presses the AI button and speaks. The device cleans the audio and streams it to an Agora RTC channel.
2. An Agora Conversational AI agent hears it, decides how to help using our coaching prompt, and speaks back.
3. The reply plays on the device speaker and the transcript shows on its screen.
4. Bot Station holds the bot configuration, pairs devices with a 6-digit code and starts each conversation.
5. Stretch: the agent logs each turn through an MCP tool, and a script builds the teacher report.

More detail and a PNG of the diagram: [docs/architecture.md](docs/architecture.md)

## How we use Agora

| Agora piece | Role in the product |
|---|---|
| Conversational AI Engine | The coach: listens (ASR), decides how to help (LLM + our prompt), speaks (TTS) in real time |
| Interruption handling | Children talk over the coach; it stops and listens |
| RTC (via WHIP on ESP32-S31) | Low-latency two-way audio between each child's device and their agent |
| Bot Station (Agent Studio) | No-code bot configuration, voice selection, device pairing, one bot for many devices (a whole class) |
| Echo cancellation / noise suppression | Each device hears its own child in a noisy classroom |
| MCP tools (stretch) | The agent logs each turn for per-child speech progress |

Agora Conversational AI is the product, not an add-on: every child gets a private, real-time speaking coach on hardware a 5-year-old can hold. See [docs/agora-usage.md](docs/agora-usage.md).

## Hardware

- **Device:** ESP-Mosaico (ESP32-S31) with microphone, speaker, 480×480 touch screen and an AI button.
- **Firmware:** Agora's `mosaico-BotStation`, unmodified. Our App ID and App Certificate go only in its local config file, which is never committed.
- **On screen:** a bulb that shows listening, thinking or speaking, and the latest transcript.
- **AI button:** starts and stops the conversation.

## Setup

1. Create an Agora project with Conversational AI enabled.
2. Create a bot in Bot Station and paste in our configuration and prompt.
3. Build and flash the firmware, join Wi-Fi, and pair the device with its 6-digit code.

Full steps: [docs/setup.md](docs/setup.md) · Flashing: [docs/flash.md](docs/flash.md) · Firmware notes: [firmware/README.md](firmware/README.md)

## Bot configuration

The coaching behaviour lives in the [bot/](bot/) folder:

- [bot/bot-config.md](bot/bot-config.md): Bot Station fields (persona, voice, welcome message, filler words)
- [bot/system-prompt.md](bot/system-prompt.md): the coaching prompt (English, pretend shop)
- [bot/system-prompt-malay.md](bot/system-prompt-malay.md): the same rules in Malay
- [bot/scenes.md](bot/scenes.md): three more scenes (clinic, asking directions, ordering food) with target phrases

## Teacher report

![Teacher report built from the sample data](docs/teacher-report.png)

*The report built from the sample data in this repo.*

One card per child: turns spoken, words per sentence, hesitations, "said → corrected" examples, target phrases used, and one "Practise next" line.

```bash
python3 teacher-report/report.py
```

Then open `teacher-report/report.html`. It uses the live log if there is one and the sample data if not. Details: [teacher-report/README.md](teacher-report/README.md)

The log comes from a small MCP server with one tool, `log_turn`, which the agent calls after each child turn: [mcp-server/README.md](mcp-server/README.md). The server is tested locally with an MCP client. Connecting it to Bot Station is a stretch step.

## Limitations and roadmap

- **No pronunciation scoring yet.** Speech-to-text turns unclear speech into clean words, so it hides pronunciation errors. Today we coach words and grammar. Next: sound-level analysis of the audio.
- **Languages.** English today. A Malay prompt is ready to test; Mandarin is next.
- **Custom device screens.** The screen shows the standard bulb and transcript. Next: pictures of the scene, stars and progress.
- **Motion and vibration.** The device's motion sensor and motor are not used yet. Next: shake to start, a buzz as praise.
- **Live classroom dashboard.** The report is built after class. Next: a live view for the teacher.

## Privacy

- No audio is recorded or stored.
- Only text transcripts are kept, per child, and in production only with parental consent.
- Designed with Malaysia's Personal Data Protection Act (PDPA) in mind.

## Team

- [Name], [role]
- [Name], [role]
- [Name], [role]

## Track

**Social Impact**

---

Repo guide: [PRD.md](PRD.md) (what and why) · [NOTES.md](NOTES.md) (what was built and how it was checked) · [docs/hackathon.md](docs/hackathon.md) (submission facts)
