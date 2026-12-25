# OpenTorquay B.1 · onboard 433 MHz radio

![Top view of the prototype](OpenTorquay.png)

**Unbuilt prototype.** Open [the KiCad 10 project](OpenTorquay.kicad_pro) with
the standard libraries installed. Keep both library tables, the local symbols
and the footprint folder together. See [schematic](OpenTorquay.pdf),
[parts budget](BOM.csv) and [actual-size fit sheet](Fit-check.pdf).

## Changes since B

- The CC1101, 26 MHz crystal and matching parts replace the Ebyte module and
  socket. This removes the socket BOM ambiguity and module overlap with the
  mounting screw. J2 is an edge SMA jack. Use a 433 MHz, 50 Ω standard SMA
  male antenna. Check the centre pin before reusing an antenna.
- The ESP32-S3-WROOM-1-N8 uses native USB Serial/JTAG. GPIO19 is D− and
  GPIO20 is D+. Both run on the top layer through ESD protection and 22 Ω
  series resistors. The UART IC and reset transistors are gone. See
  [Espressif's hardware guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html).
  The [S31](https://www.espressif.com/news/ESP32_S31_Release) adds Wi-Fi 6
  and 802.15.4. Neither is required for this bridge.
- C1 and C3 sit beside the module supply. U3 has ground copper and additional
  heat spreading vias. Use AP7361C-33E-13 with grounded tab. The ER pinout differs.
  Dissipation at 5 V input and 500 mA load is 0.85 W. Measure temperature in
  the enclosure under sustained load before deciding whether to keep the LDO.

## First build checks

1. Confirm 70 × 46 mm, nominal 1.6 mm four-layer FR4, front / GND / 3V3 /
   back. Check the [132289 drawing](https://www.amphenolrf.com/assets/file/4065786470)
   against finished thickness (1.57 mm nominal connector), enclosure, screw
   heads and antenna clearance. Hand-fit J2 after reflow. Keep the S3 antenna
   clear above and below the top edge. Its board keepout must move with U1.
2. Check the fab stackup for 90 Ω differential USB and a 50 Ω SMA launch.
   Confirm plated slots, 0.20 mm drills, exposed-pad via treatment and paste
   coverage with the assembler. Check U2 against the delivered TI package.
   The RF values follow [TI Figure 10 and Table 21](https://www.ti.com/lit/ds/symlink/cc1101.pdf).
   This is a new layout. Check the crystal load and frequency, RF matching,
   harmonics and range on hardware before production.
3. Check for shorts. Use a current-limited 5 V USB supply and check C6 for
   5 V and C7 for 3.3 V. Inspect the rails during Wi-Fi startup. USB-C uses
   two 5.1 kΩ pull-downs and has no PD negotiation.
4. Follow the [bridge setup](../../README.md) with [eglo-b1.yaml](../../eglo-b1.yaml)
   as the entry point alongside the other bridge files. Hold BOOT, tap RESET,
   release BOOT and flash over USB. Verify chip detection and reception before
   enabling transmission with the antenna fitted. Leave the existing bridge
   separate during testing.

| Signal | S3 GPIO | CC1101 pin |
|---|---:|---:|
| GDO0 TX | 9 | 6 |
| CSn | 10 | 7 |
| MOSI | 11 | 20 |
| SCLK | 12 | 1 |
| MISO | 13 | 2 |
| GDO2 RX | 14 | 3 |

## Prototype budget

US$27.45 per board in components using single-unit pricing for
[U1](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-WROOM-1-N8/15200089),
[U2](https://www.digikey.com/en/products/detail/CC1101RGPR/296-35718-1-ND/3947329)
and [J2](https://www.digikey.com/en/products/detail/amphenol-rf/132289/1989875)
plus allowances for the other 39 placements. Add US$5.35 for an
[antenna](https://www.digikey.com/en/products/detail/rf-solutions/ANT-4WHIP3H-SMA/5845730).
Excludes PCB, assembly, minimum buys, freight, taxes, cable, supply and enclosure.
The CSV is an engineering estimate. Confirm exact component choices and stock
before ordering.

Run KiCad ERC and DRC with zones refilled and schematic parity enabled.
Run `uv run --with sexpdata python verify_pins.py` from this directory for
the separate pin map and USB via checks. The custom schematic symbols use
passive pins, so ERC alone cannot validate pin functions.

Local footprints derive from KiCad 10.0.9 RF_Module:ESP32-S3-WROOM-1 and
Connector_Coaxial:SMA_Amphenol_132289_EdgeMount by the KiCad contributors.
The antenna keepout moved to the board, SMA lands stop 0.60 mm inside the
edge and conflicting silkscreen was removed. These derivatives retain the
[KiCad library licence and exception](https://www.kicad.org/libraries/license/)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
