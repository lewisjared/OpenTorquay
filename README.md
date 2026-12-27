# OpenTorquay

Control up to two EGLO Torquay ceiling fans and their LED lights from Home Assistant with one ESPHome radio bridge. You can keep using the original remotes.

- **Fans** — Five speeds, reverse direction and 1, 2, 4 or 8-hour timers.
- **Lights** — On, off and three brightness levels (10%, 50% and 100%).
- **Remote learning** — Assign a handset to each room without pairing the fans again.
- **Sleep mode** — Turn off the light and gradually slow the fan overnight.
- **Automatic cooling** — Adjust fan speed using a room temperature sensor, with a two-hour manual override.
- **State tracking** — See the last command, its source and the estimated fan and light settings.

**Compatibility** is confirmed only for the two five-speed Torquay handsets tested. The fans provide no feedback. The bridge estimates state from commands it sends or hears and can miss remote presses while transmitting.

## Choose your hardware

| Hardware | ESPHome configuration | Status |
| --- | --- | --- |
| [ESP32 DevKit with a 433 MHz CC1101 and antenna](hardware/README.md) | [eglo-bridge.yaml](eglo-bridge.yaml) | Tested on a breadboard |
| [Rev B.8 custom board](hardware/rev-b8/) with ESP32-C6, CC1101, USB-C and SMA | [eglo-b8.yaml](eglo-b8.yaml) | Untested prototype, 18 hand-soldered parts |

See the [hardware guide](hardware/README.md) for wiring and earlier board revisions. For a DevKit, disconnect power before wiring, use 3.3 V logic and connect GDO0 to GPIO17 (TX2) for transmission.

## Set up the bridge

1. Copy these files into the same ESPHome configuration directory.
   - [eglo-bridge.yaml](eglo-bridge.yaml) for both boards
   - [bridge.yaml](bridge.yaml), [room.yaml](room.yaml), [light-room.yaml](light-room.yaml) and [torquay.h](torquay.h)
   - [eglo-b8.yaml](eglo-b8.yaml) if using Rev B.8
2. In `eglo-bridge.yaml`, give `room_a_name` and `room_b_name` distinct names. Leave both remote prefixes at `"0"` for learning.
3. Add `wifi_ssid`, `wifi_password`, `eglo_api_key` and `eglo_ota_password` to ESPHome secrets. Generate the API key with `openssl rand -base64 32`.
4. In ESPHome Device Builder, install the configuration for your board over USB. Add the device to Home Assistant through the ESPHome integration.

### Learn each remote

1. Open the bridge in Home Assistant and press **Learn remote** for an empty room.
2. Within 30 seconds, press **Fan Off** on that room’s remote. This turns the fan off. Keep other remotes idle.
3. Check **Remote learning** for **Learned A** or **Learned B**. Repeat for the other room if needed.
4. Leave the bridge powered for at least a minute to save the assignments. Check that the fan area is clear before testing.

Unassigned rooms cannot transmit. The bridge rejects duplicate remotes and occupied slots.

### Calibrate the lights

Select the actual light state under **Light calibration** for each room. If the light is off and you don’t know its last brightness, turn it on first and select **On (10%)**, **On (50%)** or **On (100%)**.

Calibration updates Home Assistant without operating the light. Repeat it whenever the estimate drifts.

## Using the controls

- **Fan** resumes the last known speed or starts at full speed if unknown. After a restart, select a speed or **Off** to establish the state.
- **Timer buttons** use the fan’s built-in timer. A new timer replaces the previous one. Fan Off cancels it. The bridge forgets the estimated expiry on restart.
- **Brightness** rounds to the nearest supported level. A quick off/on cycles high → medium → low → high. Changing levels causes one or two visible off/on cycles. A remote toggle interrupts the sequence.
- **Sleep mode** turns the light off and sets speed 3, then speed 2 after 30 minutes and speed 1 after 90 minutes. It stays at speed 1. Changing the fan or enabling manual override cancels the sequence. Disabling sleep mode leaves the current speed unchanged.

## Optional automatic cooling

**Enabling this automation allows the fan to start unattended.**

1. Copy the [cooling blueprint](home-assistant/cooling.yaml) to `config/blueprints/automation/OpenTorquay/cooling.yaml` in Home Assistant.
2. Create one automation per room. Select its fan, temperature sensor (°C), **Sleep mode** and **Manual override** switches.
3. Enable the automation when you’re ready.

The automation checks every five minutes. It uses thresholds of 21, 23, 25, 27 and 29 °C with a 0.5 °C margin in each direction. It skips unavailable inputs and pauses during sleep mode or manual override.

Remote speed, Fan Off and timer presses pause cooling for two hours. For dashboard changes, enable **Manual override** yourself. Sleep mode and override reset on reboot. Disable cooling if you need it to stay paused for a longer fan timer.

## Advanced setup and troubleshooting

<details>
<summary>Set remote IDs manually or clear learned assignments</summary>

Set `eglo_a_prefix` and `eglo_b_prefix` in the bridge substitutions to `!secret eglo_a_prefix` and `!secret eglo_b_prefix`. In ESPHome secrets, use distinct nonzero 16-bit values such as `'0x1234'` and `'0x5678'`.

Learned IDs take priority. Erasing flash and reinstalling clears **both rooms and all other local preferences**.

</details>

<details>
<summary>Check remote compatibility without transmitting</summary>

1. Use a classic ESP32 DevKit and the [wiring table](hardware/README.md). Leave GDO0 disconnected. Keep any 5 V receiver separate for scope use.
2. Install [eglo-listener.yaml](eglo-listener.yaml) with the same secret names as the bridge. Give the listener a unique device name if running both devices.
3. Open ESPHome logs and look for the `eglo` tag, a 24-bit code and a repeat count.
4. For each handset, record five separate presses of speed 1, then test speed 2 and Fan Off. Note which fan responds in a private copy of [captures.csv](captures.csv).

The listener starts at 433.92 MHz with ASK/OOK. If codes don’t repeat, check wiring, modulation and the pulse filter.

</details>

<details>
<summary>Understand light timing and state estimates</summary>

- The bridge sends `0x5B` for on and `0x5C` for off. The remote sends `0xBC` to toggle.
- Each brightness step turns the light off for about half a second. Steps are two seconds apart. Turning on may take up to 3.2 seconds to avoid an unwanted step.
- The receiver requires two matching frames within 75 ms for light toggles or 150 ms for other commands. It logs toggles within 250 ms of the last accepted toggle without changing the estimate. This timing was tested in one room.
- The initial estimate is off with 100% remembered. Calibration shows **Unconfirmed** until a level is established. Optional first-boot seeds use positive values for on and negative for off, such as `50` or `-10`.
- The bridge saves estimates periodically. Sudden power loss can lose the latest change. Restarting sends no commands.

</details>

<details>
<summary>Convert oscilloscope captures</summary>

Export one press per CSV. For a 0–3.3 V signal, run the following command.

```sh
python3 scope.py A-speed1-1.csv --threshold 1.65 > A1-pulses.csv
```

Use the midpoint of the measured voltage levels. The tool accepts seconds and volts or indexed X/CH1/Start/Increment exports. Positive durations indicate high pulses and negative durations indicate low pulses, in microseconds. Boundary pulses are discarded. Run `python3 scope.py --help` for column options.

</details>

## Development

- Install Python 3, a C++17 compiler, uv and OpenSSL.
- Run `sh check.sh` to test simulated RF frames and light timing and generate ESPHome C++ with temporary credentials.
- Use synthetic test data. Keep raw captures, device IDs and credentials private.

OpenTorquay is an independent project unaffiliated with EGLO. Released under the [MIT licence](LICENSE), including version 0.1.0.
