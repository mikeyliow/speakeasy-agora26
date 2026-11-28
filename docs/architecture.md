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

![Architecture diagram](architecture.png)

- The child speaks into their own device. The firmware cleans the audio with echo cancellation and publishes it to an Agora RTC channel over WHIP/WebRTC.
- An Agora Conversational AI agent in that channel turns speech into text (ASR), decides how to help using our coaching prompt (LLM), and speaks the reply (TTS).
- The reply plays on the device speaker, and the latest transcript shows on the screen.
- Bot Station holds the bot configuration. The device pairs with it through the Device API using a 6-digit code, and Bot Station starts the conversation. One device = one child = one agent.
- Teacher insights (dotted lines): when the child finishes, the agent calls the MCP tool `save_report` once. Our server appends the report to `data/reports.jsonl`, and the same process serves a live dashboard at `/dashboard` that refreshes every 3 seconds. The agent reaches the server through a public tunnel. No audio is stored anywhere.

Our code: the bot configuration and prompt (`bot/`), the MCP server with its dashboard (`mcp-server/`) and the sample data (`teacher-report/`). The firmware is used unmodified.
