# OpenTorquay hardware

[Rev B.8](rev-b8/) is the current untested prototype with a protected transmit line, revised USB and SMA routing and 18 hand-fitted parts.

[Rev B.7](rev-b7/) uses the wide DreamLNK SMA jack and B.6 firmware. The reduced assembly leaves 17 parts for hand soldering.

[Revision B.6](rev-b6/) uses the ESP32-C6 and [its own firmware](../eglo-b6.yaml). The factory fits everything except the USB-C and SMA connectors.

[Revision B.5](rev-b5/) uses 0.30 mm drills and a two-part factory assembly option. Local reflow is required for the ESP32-S3.

[Revision B.4](rev-b4/) uses 0603 and 0805 chip parts and includes a partial assembly option.

[Revision B.3](rev-b3/) uses the Adafruit 1865 edge jack and B.1 firmware.

[Revision B.2](rev-b2/) shrinks the PCB to 50 × 46 mm and uses the B.1 firmware profile.

[Revision B.1](rev-b1/) puts the CC1101 and SMA on the PCB and uses an ESP32-S3.
It requires the B.1 firmware profile.

[Revision B](integrated/) integrates the ESP32, USB-C and regulator.
Revision A below accepts the original development board.

The tested breadboard uses a classic ESP32 DevKit and an Ebyte E07-M1101D
433 MHz module with an antenna. Use 3.3 V logic and a common ground.
Verify module orientation before applying power.

| Radio signal | DevKit |
|---|---|
| VCC | 3V3 |
| GND | GND |
| SCK | GPIO18 |
| SO / MISO | GPIO19 |
| SI / MOSI | GPIO23 |
| CSN | GPIO21 |
| GDO2 / RX | GPIO22 |
| GDO0 / TX | GPIO17 (TX2) |

Leave TX disconnected for the receive-only listener on a breadboard.
The carrier connects TX permanently.

## Revision A · prototype

![Bare carrier rendered in KiCad](carrier/OpenTorquay.png)

Open [the project](carrier/OpenTorquay.kicad_pro) with KiCad 10. Keep the
project symbol and footprint libraries alongside it. See the
[schematic](carrier/OpenTorquay.pdf) and [full-size fit check](carrier/Fit-check.pdf).
The PCB is a 76.20 × 43.18 mm two-layer carrier with four 3.2 mm mounting
holes. It uses the DevKit USB connector for power and programming.
No additional power source or level shifter is required.

| Reference | Qty | Part |
|---|---:|---|
| J1, J2 | 2 | 1×15 female socket, 2.54 mm pitch, 25.40 mm between rows |
| J3 | 1 | 2×4 female socket, 2.54 mm pitch |
| C1 | 1 | 100 nF ceramic, 10 V or higher, 2.54 mm lead pitch |
| C2 | 1 | 10 µF non-polar ceramic, 10 V or higher, 2.54 mm lead pitch |
| Modules | 1 each | 30-pin ESP32 DevKit and E07-M1101D-SMA with 433 MHz antenna |

Use capacitors with bodies small enough to fit the 6.35 mm spacing between centres.
J1 pin 1 is 3V3 and J2 pin 1 is VIN. With the USB end up, the radio
antenna points left and the square J3 pad at bottom right is pin 1 (GND).
Verify the [Ebyte pinout](https://techfun.sk/wp-content/uploads/2020/10/E07-M1101D-SMA_Usermanual_EN_v1.30.pdf#page=5)
against your board revision. Keep the ESP32 antenna clear of metal.

**Before ordering**, print the fit check at actual size, measure the outline
and align both modules with the holes. Check row spacing, USB access, radio
orientation, standoff positions and capacitor clearance. KiCad checks cover
the electrical layout. Module envelopes and RF performance have not been
verified on a physical prototype. Do not assume other 30-pin boards fit.
