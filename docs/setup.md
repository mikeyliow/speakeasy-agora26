# End-to-end setup

## A. Mac prerequisites
- `xcode-select -p` prints a path (else `xcode-select --install`) — Command Line Tools only, not the Xcode app
- `brew install python cmake ninja` (Python ≥ 3.10)
- ~10 GB free disk; fast internet (phone hotspot if venue Wi-Fi is slow)
- USB **data** cable

## B. Agora Console — DONE
- Project created, Conversational AI Engine ON, App Certificate enabled.
- App ID / Certificate stored only in `../mosaico-BotStation/sdkconfig.local` (gitignored).
- Temp RTC token from the console is NOT needed (firmware signs its own WHIP token; Bot Station handles conversation tokens).

## C. Bot Station
1. Portal: **https://botstation.agora.io** — matches the firmware's Device API (`https://botstation.agora.io/api`), the overseas/English default in every Agora device repo (agora-esp32-devkit, agent-studio-device-firmware, mosaico-BotStation). No repo references the sg3 domain.
2. Sign in with the Agora account → Create Bot → select the Agora project above.
3. Paste config from `../bot/bot-config.md` and `../bot/system-prompt.md`. Save.
4. **Preview** in the browser and test the show-and-tell flow (`../demo/test-lines.md`). Fix the prompt here before touching hardware.

## D. Firmware config — `../mosaico-BotStation/sdkconfig.local`
Already created with App ID, Certificate, Device API URL, WHIP URL, hardware model. Optional: `CONFIG_MYBOT_WIFI_SSID` / `CONFIG_MYBOT_WIFI_PASSWORD` (2.4 GHz or phone hotspot; no captive-portal Wi-Fi).

## E. Build and flash (macOS terminal)
```
cd ~/dev/agora-hackaathon-26/mosaico-BotStation
python3 scripts/bootstrap.py --install-idf      # long; several GB
bash scripts/idf.sh --preview set-target esp32s31
bash scripts/idf.sh build
# download mode: device off → hold Boot → press Power
ls /dev/cu.*
bash scripts/idf.sh -p /dev/cu.usbmodemXXXX flash
# optional logs after reboot (runtime port differs):
bash scripts/idf.sh -p /dev/cu.usbmodemYYYY monitor --no-reset
```
This replaces the Mosaico firmware. Recovery: https://mosaico.ai/en/firmware.

## F. First boot and pairing
- Join Wi-Fi on the touchscreen. Device syncs time via NTP (ntp.aliyun.com / pool.ntp.org) before connecting — if stuck on "Connecting", switch to a phone hotspot.
- 6-digit code appears → Bot Station: bot ⋯ → Devices → Pair a new device → enter code (valid 5 min).
- Conversation starts. Orange AI button = start/stop. Tap bulb/Chat = latest transcript.

## Troubleshooting
- Build fails → give the full log to the coding agent.
- Pairs but no audio/agent → check App ID/Cert belong to the same project as the bot.
- Want Mosaico back → reflash official firmware.
