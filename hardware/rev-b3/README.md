# OpenTorquay B.3 · compact 433 MHz bridge

![B.3 KiCad render](OpenTorquay.png)

[KiCad 10 project](OpenTorquay.kicad_pro) · [Schematic](OpenTorquay.pdf) ·
[Actual-size fit sheet](Fit-check.pdf) · [Complete parts budget](BOM.csv)

Unbuilt prototype. Keep the 50 × 46 mm four-layer stack and [B.1 firmware
profile](../../eglo-b1.yaml). Follow the [B.1 bring-up procedure](../rev-b1/)
with the connector and purchasing changes below. Keep the ESP antenna clear
of metal and move its board keepout with U1. Check the lower left fastener
against J1. B.3 retains the [B.2 RF layout improvements](../rev-b2/).

## Fitting J2

Use [Adafruit 1865](https://www.adafruit.com/product/1865) and a standard
50 Ω SMA male 433 MHz antenna. The B.2 connector is incompatible.
The [C2387-001 drawing](https://cdn-shop.adafruit.com/product-files/1865/C2387-001_datasheet.pdf)
shows 1 mm ground tabs centred at ±2.75 mm. The [Adafruit Eagle library](https://github.com/adafruit/Adafruit-Eagle-Library/blob/master/adafruit.lbr)
uses ±2.54 mm for SMA_EDGELAUNCH. B.3 uses 1.60 mm wide lands at ±2.68 mm
on both faces to cover either nominal position. The 1.30 mm RF land is on top.
All five lands are 4.10 mm long, starting 0.55 mm inside the edge.

- Confirm the **finished** edge fits the 1.75 mm minimum slot. A nominal
  1.60 mm board leaves 0.15 mm before fabrication tolerances. A +10% thickness variation reaches 1.76 mm.
  Specify a maximum below 1.75 mm or sort prototypes by thickness. Dry fit a sample
  before committing to a batch. Check the centre pin sits close to the RF land.
- Hand solder after reflow with the centre contact on the component side.
  Solder all four shell tabs. Check continuity and isolation before power.
  J2 has no paste apertures. Allow about 9.5 mm beyond the edge plus the antenna.
  The [STEP envelope](OpenTorquay.pretty/SMA-1865.step) models the nominal
  body and contacts with simplified thread and socket geometry.
- Check the 50 Ω launch against the fabricator's stackup, then measure matching,
  harmonics and range. Confirm USB impedance, crystal frequency, exposed-pad
  soldering, LDO temperature and rail droop during Wi-Fi startup.

## Five-board budget

The [JLC BOM](JLC-BOM.csv) and [placement file](JLC-CPL.csv) cover 39 placements.
Check live stock, orientation, origin, substitutions and feeder fees in the
assembly preview. Hand fit J1, J2, SW1 and SW2. J1 is fine pitch.

| Item | USD per board |
|---|---:|
| Automated placements, first-tier catalogue estimates | 7.99 |
| USB-C and two buttons, budget allowances | 2.65 |
| Adafruit 1865 | 2.50 |
| Components before antenna | 13.14 |
| With [new antenna](https://www.digikey.com/en/products/detail/rf-solutions/ANT-4WHIP3H-SMA/5845730) | 18.49 |

C3, C7 and C8 use [C15850](https://jlcpcb.com/partdetail/16532-CL21A106KAYNNNE/C15850),
10 µF 25 V X5R 0805. Check effective capacitance at 3.3 V. R171 moves to
[Basic 0603 C23206](https://jlcpcb.com/partdetail/C23206), still 56 kΩ 1%.
Twelve Extended types would add US$36 per batch at the [published fee](https://jlcpcb.com/help/article/pcb-assembly-faqs)
before exemptions. PCB, assembly, minimum quantities, freight, tax, case and
power supply are extra. Reuse a compatible whip to save US$5.35 per unit.

## Verification

Independent review of the B.3 copper, mask, paste and drill exports found
3.25 mm signal and 3.35 mm ground overlap along the board, with at least
0.255 mm between the nearest via annulus and ground land opening.

Run KiCad ERC and DRC with refill and schematic parity. The custom symbols use
passive pins. Independently check nets and connector geometry from this directory.

```sh
uv run --with sexpdata python verify_pins.py
uv run --with sexpdata python verify_sma.py
```

The local S3 and RGP0020H footprints retain the [B.2 KiCad credits and
licence](../rev-b2/#j2-fit-check) including the board keepout and modified
thermal pad. The 1865 footprint and [model generator](make_jack.py) are original.
