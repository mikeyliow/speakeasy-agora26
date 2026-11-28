# Flash the Mosaico (Agora firmware)

Firmware is already built: `~/dev/agora-hackaathon-26/mosaico-BotStation/build/mosaico_mybot.bin`

## 1. Connect
- USB **data** cable from Mac → Mosaico USB-C.

## 2. Download mode
1. Turn the device **off** (short-press Power if it's on).
2. **Hold Boot**, then **press Power once**, then release Boot.
   (Boot is on the other side of the USB-C port from Power.)

## 3. Find the port
```
ls /dev/cu.*
```
Look for `/dev/cu.usbmodem…`. If none appears, retry step 2 or swap the cable.

## 4. Flash
```
cd ~/dev/agora-hackaathon-26/mosaico-BotStation
bash scripts/idf.sh -p /dev/cu.usbmodemXXXX flash
```
Wait for `Hash of data verified` / `Hard resetting`. Don't touch the device meanwhile.

## 5. Boot
- Press **Power** if it doesn't restart by itself.
- Expect a cream/peach dashboard with a bulb in the middle.

## 6. Wi-Fi
- Tap the **Wi-Fi badge** → pick a **2.4 GHz** network or phone hotspot (no login-page Wi-Fi) → enter password.
- It syncs the clock, then shows a big **6-digit code** → tell Claude the code (valid 5 min).

## If something's wrong — logs
```
ls /dev/cu.*                      # port name changes after reboot
bash scripts/idf.sh -p /dev/cu.usbmodemYYYY monitor --no-reset
```
Exit: `Ctrl + ]`. Paste errors to Claude.

| Problem | Fix |
|---|---|
| `No serial data received` / port busy | Re-enter download mode (step 2); close other serial monitors |
| No `/dev/cu.usbmodem…` | Different cable (must be data), different USB port |
| Stuck on "Connecting…" | Switch to phone hotspot (NTP/HTTPS may be blocked) |
| Want the original Mosaico back | https://mosaico.ai/en/firmware → Latest Official Firmware |

## Device controls after pairing
- **Orange AI button (top):** start/stop conversation
- **Tap the bulb / Chat:** latest transcript
- **Bulb colours:** teal connecting · green listening · yellow thinking · orange speaking · red error
