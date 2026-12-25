# OpenTorquay B.4 · hand assembly

[Placement guide and checklist](Assembly.pdf) · [KiCad 10 project](OpenTorquay.kicad_pro) ·
[Schematic](OpenTorquay.pdf) · [Fit sheet](Fit-check.pdf) · [All 43 parts](BOM.csv)

![B.4 top view](OpenTorquay.png)

The board is 50 × 46 mm. All 21 former 0402 placements are now 0603.
The hand-fit parts are 30 × 0603 including the LED, four 0805 capacitors
and the SMA jack. Sizes are imperial. The ESP32-S3 and CC1101 have hidden
ground contacts. Plan for reflow or partial factory assembly.

## For a soldering iron

1. Quote the eight fine-pitch, thermal-pad and mechanical parts together using
   [Partial-BOM](Partial-BOM.csv) and [Partial-CPL](Partial-CPL.csv). Confirm
   sourcing for USB4105-GF-A and both B3U-1000P switches before accepting
   the quote. Their part codes are blank. Check orientation and placement
   in the assembler preview. Request paste only on these eight parts.
2. Use the [hand-fit list](Hand-fit.csv) and the [placement guide](Assembly.pdf)
   with USB facing down. Sort unmarked capacitors and inductors by value
   before opening the strips. Start with the radio parts near U2. Tack one pad
   with flux, align the part with tweezers, then solder the other end and
   inspect both joints. The ground plane can draw heat from the tip.
3. D2's cathode faces the left edge. Install the [1865 jack](../rev-b3/#fitting-j2)
   last. Check the finished board is below 1.75 mm at the jack and solder both
   sides. Check for shorts before applying power. Follow the [B.1 bring-up
   procedure](../rev-b1/) using [the unchanged ESPHome profile](../../eglo-b1.yaml).

For the alternative 39-placement build, use [JLC-BOM](JLC-BOM.csv) and
[JLC-CPL](JLC-CPL.csv). That leaves J1, J2 and both switches for local fitting,
including the fine-pitch USB connector. The complete parts estimate is
US$13.20 plus an optional US$5.35 antenna, excluding PCB, assembly, fees,
minimum quantities, shipping and taxes. Confirm prices and stock at order time.

## Prototype limits and checks

The 0603 RF inductors and capacitors preserve the nominal values in
[TI's 433 MHz circuit](https://www.ti.com/lit/ds/symlink/cc1101.pdf).
Package parasitics, geometry and crystal routing have changed. Check
frequency, RF matching, output spectrum and range on a prototype. Verify
stackup, USB impedance, rail droop and regulator temperature. Keep the
antenna rule area aligned with U1 and check screw and enclosure clearance.

Run KiCad ERC and DRC with schematic parity and zone refill. To regenerate
the partial files, first export top-side KiCad positions as positions.csv
in mm using the board origin. Update all purchasing inputs if parts change.
Run from this directory with KiCad 10 and uv installed.

```sh
uv run --with sexpdata python verify_pins.py
uv run --with sexpdata python verify_sma.py
uv run --with sexpdata python assembly.py
uv run --with sexpdata python partial_paste.py /tmp/torquay-paste kicad-cli
```

For partial assembly replace the normal front paste Gerber with the generated
Partial-F_Paste.gtp. Keep only one front paste layer. The intermediate PCB is
for stencil generation only. Preserve the [KiCad footprint credits and
licence](../rev-b2/#j2-fit-check) for U1 and U2. The [1865 model](make_jack.py)
is a simplified mechanical envelope.
