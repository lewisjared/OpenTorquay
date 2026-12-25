# OpenTorquay

An independent ESPHome RF bridge for EGLO Torquay fans with stepped LED lights.
The listener example is receive-only. The two-room bridge adds fan and light controls.

[Rev B.6](hardware/rev-b6/) is the prototype with ESP32-C6, onboard CC1101, SMA and native USB.
It uses [eglo-b6.yaml](eglo-b6.yaml) alongside the bridge files below.

## Install the bridge

Download a tagged source archive and copy `eglo-bridge.yaml`, `bridge.yaml`,
`room.yaml`, `light-room.yaml` and `torquay.h` together into ESPHome's config
directory. Use [the wiring table](hardware/README.md), including TX.
Set the Wi-Fi, API encryption and OTA secrets described below. Choose unique
`room_a_name` and `room_b_name` labels before flashing. Run the bridge or
the listener on a board, never both under the same device name.

1. Start with both prefixes at zero for learning. Alternatively set two distinct
   nonzero 16-bit prefixes using local ESPHome secrets.
2. Open the ESPHome device in Home Assistant and press **Learn remote** for
   one empty room. Press **Fan Off** on its handset within 30 seconds. This
   turns off the fan. Keep other remotes idle while learning.
3. Check **Remote learning** for Learned A or Learned B. Repeat for the
   second room. The bridge learns the first matching repeated Off code.
   No pairing procedure on the fan itself is required.
4. Leave power connected for at least a minute for flash preferences to save.
   Verify the controls with the area clear. Calibrate the lights below.

A learned prefix takes priority over a configured prefix. The learn button
rejects occupied slots and duplicate IDs. To clear learned assignments,
erase the device's flash and reinstall (this resets both slots and all other
local preferences). Unassigned rooms do not transmit. This release exposes
two slots. Only the five-speed Torquay handsets tested are known to match.

## Home Assistant controls

- **Sleep mode** sends light off and fan speed 3, then speed 2 after 30
  minutes and speed 1 after 90 minutes total. It stays at speed 1 until
  changed. Disabling the switch stops future steps and leaves the current
  speed alone. A fan control change or manual override cancels the ramp.
- **Manual override** blocks the supplied cooling automation for two hours.
  Physical speed, fan off and timer presses activate it. Turn it off early
  to allow cooling at the next check. For changes via the dashboard, enable
  override yourself if you want to hold a speed. These switches reset on boot.
- **Automatic cooling** is optional. Copy [the blueprint](home-assistant/cooling.yaml)
  to `config/blueprints/automation/OpenTorquay/cooling.yaml`. Create one
  automation per room, selecting the fan, its two switches and a room
  temperature sensor in °C. Enabling it permits unattended starts. Every
  five minutes it evaluates thresholds of 21, 23, 25, 27 and 29 °C with
  a 0.5 °C margin in each direction. It skips unavailable inputs and pauses
  during sleep or override. The native fan timers are independent of this
  routine, so disable cooling when you want a longer guaranteed pause.

## Optional receive-only capture

Use a spare classic ESP32 DevKit with a 433 MHz CC1101 and antenna. Check the
board and module labels first. The example assumes a 3.3 V radio and logic.
Connect VCC to 3V3, GND to GND, SCK to GPIO18, SO to GPIO19, SI to GPIO23,
CSN to GPIO21 and GDO2 to GPIO22. Leave GDO0 disconnected. The separate
5 V receiver is for the scope only.

In ESPHome Device Builder, create a new device and adapt eglo-listener.yaml.
Keep your generated API and OTA settings and Wi-Fi secrets. If using the
example verbatim, define wifi_ssid, wifi_password, eglo_api_key (32 random
bytes encoded as base64) and eglo_ota_password in Device Builder secrets.
Verify the board and pins before installing over USB.

Open Logs. Look for the eglo log tag with a 24-bit code and repeat count. Record five separate speed 1 presses on each handset, then speed 2
and off. Use a local copy of captures.csv to note which fan responded.
433.92 MHz and ASK/OOK are trial settings. If nothing repeats, check the
wiring, modulation and pulse filter before concluding the remote is incompatible.

## Ceiling lights

Select the observed state in each room’s light calibration dropdown before
using presets. If the light is off and its last level is unknown, switch it
on, observe it and select On (10%), On (50%) or On (100%). Calibration never
transmits. The dropdown reports Unconfirmed until a level is established.
The default estimate is off with 100% remembered. The signed seed value
sets the first estimate only. For example 50 means on at medium brightness
and -10 means off with low brightness remembered.

The slider rounds to 10%, 50% or 100%. The bridge sends 0x5B for on and
0x5C for off. Changing levels requires one or two visible off/on cycles,
each off for about half a second with two seconds between cycles. A rapid
power-on request may wait up to 3.2 seconds to avoid an unintended step.
Handset toggles (0xBC) interrupt the sequence. A quick handset off/on
advances high → medium → low → high. The bridge saves estimates to flash
periodically, so a sudden power loss can lose the latest change. Restoration
does not send a command. Missed RF packets can cause drift. Correct the
estimate from the dropdown if necessary.

## Optional scope capture

Export one press per CSV. Run
`python3 scope.py A-speed1-1.csv --threshold 1.65 > A1-pulses.csv`
for a 0–3.3 V signal. Choose the midpoint of the observed levels.
The tool accepts seconds and volts or indexed X/CH1/Start/Increment exports.
Positive durations are high and negative durations are low, in microseconds.
Boundary pulses are discarded. See `python3 scope.py --help` for column options.

## Development

Run `sh check.sh` with Python 3, a C++17 compiler, uv and OpenSSL. This runs synthetic tests and
generates ESPHome C++ using temporary credentials. Tests simulate RF frames and light timing.
Keep raw captures, device identifiers and credentials private. Use synthetic
fixtures for contributions. The project is unaffiliated with EGLO.

## Two-room bridge

After identifying each remote, connect CC1101 GDO0 to TX2 (GPIO17) with
power disconnected. Use eglo-bridge.yaml instead of the listener, with
bridge.yaml, room.yaml, light-room.yaml and torquay.h alongside it. For manual provisioning, reference eglo_a_prefix and eglo_b_prefix
with !secret in the substitutions and set them in secrets.yaml to distinct quoted hexadecimal strings such as '0x1234'
and '0x5678'. Adjust the room labels in eglo-bridge.yaml. This is experimental
and assumes the same command mapping as the two five-speed handsets tested.

Each fan has five speeds (20% steps). Turning on resumes the last known
speed, or defaults to full speed if no speed has been observed. The legacy light and reverse buttons send one toggle each. Sleep buttons send the handset's
1, 2, 4 or 8 hour timer command. A second timer replaces the estimated
expiry, and off cancels it. At expiry only the displayed state changes.
Timer estimates are lost on reboot. After restart, use an explicit speed or
off to establish state. No command is transmitted on boot.

The receiver uses two matching frames within 75 ms for light toggles and 150 ms for other commands.
For each room, the bridge logs physical light toggles but skips the state update
when a press starts less than 250 ms after the last accepted light toggle.
This provisional timing estimate is based on remote tests in one room.
The last-command sensors identify the command source. The bridge cannot
confirm motor or light state, detect missed commands or hear the remote
while transmitting. A light button is a short press only.

## Licence

OpenTorquay is available under the [MIT licence](LICENSE), including version 0.1.0.
