# SpeakEasy: a speaking coach in every child's hand

**One line:** every child aged 4–6 holds their own AI coach during show-and-tell; it listens to their story, helps when they get stuck and practises their mistakes with them, so every child is heard.

Physical AI Hackathon Malaysia 2026 (Agora × Espressif) · **Track: Social Impact**

## Problem

- Ages 4–6 are the key window for speech development.
- In a class of 30, one teacher cannot listen to every child during speaking activities.
- Shy children speak the least, mistakes go uncorrected, and nobody tracks each child's progress.

## Solution

- **One device per child.** A palm-size ESP-Mosaico that listens only to its own child.
- **Show-and-tell.** Each child tells their device a short story: "What did you do on the weekend?" It listens first and does not interrupt to correct.
- **Hesitation support.** When a child says "um" or stops mid-sentence, it finishes the sentence with them: "You can say: And then we ate ice cream."
- **Gentle correction.** It never says "wrong". After the story it practises each mistake once: "We say: I went to the zoo. Your turn!" Then it tells the child their own short report.
- **Teacher insights.** When a child finishes, the coach saves a short text report. A live dashboard shows where the class and each child are struggling: pronunciation, grammar, wrong words or hesitation.

Replies are 15 words or fewer, apart from the closing report, so the child does most of the talking.

## Demo

Live teacher dashboard (sample data): **https://speakeasy-agora26-production.up.railway.app**

Video (2 minutes): **[add video link here]** · 30-second concept video: [docs/demo.mp4](docs/demo.mp4)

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

    subgraph stretch["Teacher insights (our code, one process)"]
        mcp["mcp-server, tool save_report"]
        data[("data/reports.jsonl")]
        report["Live teacher dashboard: /dashboard"]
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

    llm -.->|"MCP tool call at session end: save_report"| mcp
    mcp -.-> data
    data -.-> report
```

1. The child presses the AI button and speaks. The device cleans the audio and streams it to an Agora RTC channel.
2. An Agora Conversational AI agent hears it, follows our coaching prompt (listen, help when stuck, practise, report), and speaks back.
3. The reply plays on the device speaker and the transcript shows on its screen.
4. Bot Station holds the bot configuration, pairs devices with a 6-digit code and starts each conversation.
5. When the child finishes, the agent saves a report through an MCP tool, and it appears on the live teacher dashboard.

More detail and a PNG of the diagram: [docs/architecture.md](docs/architecture.md)

## How we use Agora

| Agora piece | Role in the product |
|---|---|
| Conversational AI Engine | The coach: listens (ASR), decides how to help (LLM + our prompt), speaks (TTS) in real time |
| Interruption handling | Children talk over the coach; it stops and listens |
| RTC (via WHIP on ESP32-S31) | Low-latency two-way audio between each child's device and their agent |
| Bot Station (Agent Studio) | No-code bot configuration, voice selection, device pairing, one bot for many devices (a whole class) |
| Echo cancellation / noise suppression | Each device hears its own child in a noisy classroom |
| MCP tools | The agent saves each child's session report to our server, which feeds the teacher dashboard |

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
- [bot/system-prompt.md](bot/system-prompt.md): the coaching prompt (English, show-and-tell in three steps: story, practise, report)
- [bot/system-prompt-malay.md](bot/system-prompt-malay.md): the same three steps in Malay
- [bot/scenes.md](bot/scenes.md): three more topics (clinic visit, the way to school, ordering food) with target phrases

## Teacher dashboard

![Teacher dashboard with the sample data](docs/teacher-dashboard.png)

*The dashboard showing the sample data in this repo.*

- **Where the class is struggling:** four totals (pronunciation, grammar, wrong words, hesitation), with the biggest one marked.
- **Students:** one row per child with their main struggle and two examples, such as "tree monkeys → three monkeys". A child with no issues shows "Doing well".
- **Conversation history:** click a student to read each of their conversations, with mistakes underlined, the moments they got stuck, and the words practised.
- **How it works tab:** the flow, how to use it, a button that adds a made-up session through the real `save_report` call, and reference links.
- The page refreshes every 3 seconds, so a report appears moments after a child finishes.

![One student's conversation history](docs/student-detail.png)

```bash
cd mcp-server && python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python server.py --seed
```

Then open http://localhost:8765/dashboard. `--seed` loads the sample sessions. The same server is deployed on Railway at https://speakeasy-agora26-production.up.railway.app.

The same process is the MCP server: the agent calls its `save_report` tool once per session. Details and the Bot Station hookup: [mcp-server/README.md](mcp-server/README.md). The server and dashboard are tested locally with an MCP client; the link from Bot Station needs a public tunnel.

## Limitations and roadmap

- **No pronunciation scoring yet.** Speech-to-text turns unclear speech into clean words, so it hides most pronunciation errors. Today we coach words and grammar, and practise a pronunciation slip only when it shows in the transcript ("tree" for "three"). Next: sound-level analysis of the audio.
- **Languages.** English today. A Malay prompt is ready to test; Mandarin is next.
- **Custom device screens.** The screen shows the standard bulb and transcript. Next: pictures of the scene, stars and progress.
- **Motion and vibration.** The device's motion sensor and motor are not used yet. Next: shake to start, a buzz as praise.
- **Dashboard is local.** It runs on the teacher's laptop with no login. Next: hosted, with accounts and progress over weeks.

## Privacy

- No audio is recorded or stored.
- Only text transcripts are kept, per child, and in production only with parental consent. The demo dashboard has no login, so it is for local use only.
- Designed with Malaysia's Personal Data Protection Act (PDPA) in mind.

## Team

- [Name], [role]
- [Name], [role]
- [Name], [role]

## Track

**Social Impact**

---

Repo guide: [PRD.md](PRD.md) (what and why) · [NOTES.md](NOTES.md) (what was built and how it was checked) · [docs/hackathon.md](docs/hackathon.md) (submission facts)
