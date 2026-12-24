# OpenTorquay B · USB-C prototype

![KiCad render with empty radio socket](OpenTorquay.png)

Open [the project](OpenTorquay.kicad_pro) in KiCad 10 with the standard
libraries installed. Keep the two library tables, local symbols and footprint
folder alongside it. See the [schematic](OpenTorquay.pdf), [parts list](BOM.csv)
and [1:1 fit sheet](Fit-check.pdf). The board has not been fabricated.

## Assembly

- 70 × 46 mm, four copper layers, nominal 1.6 mm FR4. Use front signals,
  ground, 3.3 V and back signals in that order. Confirm 0.20 mm thermal drills,
  0.17 mm minimum hole clearance and plated USB slots with the fabricator.
  Review the USB traces and reference planes against their actual stackup.
  No impedance or EMC qualification has been performed.
- U1 is an [ESP32-WROOM-32E-N4](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf)
  with a PCB antenna. Allow 5.55 mm overhang at the north edge. The antenna
  copper keepout is a **board rule area**. Move it with U1. Keep metal and
  other parts out of the antenna volume.
- J2 takes a **female** 2×4 socket on a 2.54 mm grid. The header land pattern
  preserves Ebyte pin numbering. Pin 1 is upper left, GND. Pin 2 is upper
  right, 3V3. Plug in the [E07-M1101D-SMA](https://techfun.sk/wp-content/uploads/2020/10/E07-M1101D-SMA_Usermanual_EN_v1.30.pdf)
  with SMA pointing right. The STEP and render omit the removable radio and
  its antenna. Check their clearance separately before designing the enclosure.
- Use the [AP7361C-33E-13](https://www.diodes.com/datasheet/download/AP7361C.pdf)
  with grounded tab. The ER variant has different pins. Use 1% resistors,
  X5R/X7R ceramics rated at least 10 V and check effective capacitance under
  DC bias. D2 is the green power indicator. SW1 and SW2 use Omron B3U-1000P.
- USB-C is a 5 V sink with two 5.1 kΩ resistors, USBLC6 data protection
  and a [CH340C](https://www.lcdwiki.com/res/PublicFile/CH340C_en.pdf)
  USB serial interface. There is no PD negotiation. Use a suitable 5 V supply
  with at least 1 A available. Check port current limits when flashing.

## First article

1. Check the printed template at actual size. Confirm J2 orientation and USB
   access. Inspect the exposed pad and USB joints after assembly.
2. Leave J2 empty. Check for shorts, then power from a current-limited source.
   Check 5 V at C6 and 3.3 V at C7 and J2 pin 2 relative to pin 1.
3. With the old bridge offline, use a USB data cable to flash the existing
   ESPHome bridge configuration. Q1 and Q2 provide automatic boot control.
   For manual flashing, hold BOOT, tap RESET and release BOOT.
4. Disconnect power before installing the radio with its antenna. Verify
   chip detection and passive reception before transmitting. Check rail droop,
   regulator temperature under Wi-Fi load and range in both rooms. Only one
   bridge should be running a given device name or automation at a time.

## Verification and attribution

Run KiCad ERC and DRC with zone refill and schematic parity enabled. The
schematic uses passive pin symbols. Also run `uv run --with sexpdata python
verify_pins.py` to compare routed nets with the expected electrical mapping.

The local WROOM land pattern derives from KiCad 10.0.9 RF_Module:ESP32-WROOM-32E
by the KiCad library contributors. The keepout moved to the board and covers
its four copper layers. The derived footprint retains the
[KiCad library licence and exception](https://www.kicad.org/libraries/license/)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
