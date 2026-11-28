# Architecture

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

![Architecture diagram](architecture.png)

- The child speaks into their own device. The firmware cleans the audio with echo cancellation and publishes it to an Agora RTC channel over WHIP/WebRTC.
- An Agora Conversational AI agent in that channel turns speech into text (ASR), decides how to help using our coaching prompt (LLM), and speaks the reply (TTS).
- The reply plays on the device speaker, and the latest transcript shows on the screen.
- Bot Station holds the bot configuration. The device pairs with it through the Device API using a 6-digit code, and Bot Station starts the conversation. One device = one child = one agent.
- Stretch (dotted lines): after each child turn the agent calls the MCP tool `log_turn`. Our small server appends the turn to `data/turns.jsonl`, and `teacher-report` turns that file into a one-page summary per child. No audio is stored anywhere.

Our code: the bot configuration and prompt (`bot/`), the MCP server (`mcp-server/`) and the report (`teacher-report/`). The firmware is used unmodified.
