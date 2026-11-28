# How we use Agora (for the submission's "Agora explanation")

| Agora piece | Role in the product |
|---|---|
| Conversational AI Engine | The coach: listens (ASR), decides how to help (LLM + our prompt), speaks (TTS) in real time |
| Interruption handling | Kids talk over the coach; it stops and listens |
| RTC (via WHIP on ESP32-S31) | Low-latency two-way audio between each child's device and their agent |
| Bot Station (Agent Studio) | No-code bot config, voice selection, device pairing, one bot → many devices (a whole class) |
| Echo cancellation / noise suppression | Each device hears its own child in a noisy classroom |
| MCP tools (stretch) | Agent logs each turn for per-child speech progress |

Line for the pitch: "Every child gets a private, real-time speaking coach — built on Agora Conversational AI, running on hardware a 5-year-old can hold."
