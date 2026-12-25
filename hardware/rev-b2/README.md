# OpenTorquay B.2 · compact prototype

![Board with native USB and edge SMA](OpenTorquay.png)

[KiCad 10](OpenTorquay.kicad_pro) · [Schematic](OpenTorquay.pdf) ·
[Print at 100%](Fit-check.pdf) · [All 43 placements](BOM.csv)

The PCB is 50 × 46 mm. Allow extra space for the ESP antenna overhang,
USB plug, SMA barrel and whip. Mounting holes and controls moved since B.1.
Use small nonconductive fasteners and check the lower left head against J1.
Keep metal away from the ESP antenna. The four-layer antenna keepout must
move with U1. The [B.1 ESPHome profile](../../eglo-b1.yaml), pin map and
[bring-up procedure](../rev-b1/README.md) still apply. D2 is now red.

## RF review and changes

An independent layout review of B.1 checked the circuit against
[TI Figure 10 and Table 21](https://www.ti.com/lit/ds/symlink/cc1101.pdf).
B.2 retains the 433 MHz network and changes three areas.

- BOOT stays above the matching network. CS changes layer farther from X1.
- U2 pins 14 and 15 each have a bypass path. The 3V3 feeds for C40, C90 and
  C110 approach the pad from the side, keeping vias off the chip-to-pad traces.
- U2 has five ground vias in a cross. Four 0.85 mm square mask and paste
  windows centred at ±0.65 mm avoid the 0.20 mm drills. Confirm mask registration,
  via tenting and paste coverage before assembly. Inspect the exposed pads
  under U1 and U2 for solder loss.

This board is unbuilt. Confirm a 1.6 mm four-layer stack (signals, GND, 3V3,
signals), USB impedance, SMA fit and 50 Ω launch with the fabricator. Check
regulator temperature, crystal frequency, RF match, harmonics and range on
the first unit. KiCad ERC uses passive symbols. Also run DRC with refill and
schematic parity, then run `uv run --with sexpdata python verify_pins.py`.

## Five-board purchasing plan

Use [JLC-BOM](JLC-BOM.csv) and [JLC-CPL](JLC-CPL.csv) together for a draft
quote. Check pin 1, polarity, rotation, origin, footprint substitutions and
stock in the assembly preview. Both files omit J1, J2, SW1 and SW2. Source
these separately and solder locally. The [USB4105-GF-A](https://jlcpcb.com/partdetail/USB4105-GF-A/C3020560)
showed no available presale quantity. J1 is fine pitch, so arrange sourcing
with the assembler if hand fitting it is impractical.

The 39 automated placements total about US$8.41 per board using public
first-tier prices at the time of review. The four manual parts add US$11.76
using B.1 allowances, including the [US$9.11 SMA](https://www.digikey.com/en/products/detail/amphenol-rf/132289/1989875).
Validate the L122 Murata HN series substitution and Y1 load on the prototype.

The CSV uses base for Basic and expand for Extended. At the
[JLCPCB FAQ rate](https://jlcpcb.com/help/article/pcb-assembly-faqs) of US$3
per Extended type, 13 types add US$39 per batch before any discounts.
Recheck these fees at quote time. Excludes board fabrication, other assembly
charges, minimum quantities, tax, freight, power supply and case.

## J2 fit check

Retain Amphenol 132289. Run `uv run --with sexpdata python verify_sma.py`
in this directory to check the routed board and BOM. B.2 has a 1.50 × 4.48 mm
top signal pad and four ground lands of the same size at ±4.25 mm, starting
0.60 mm in from the board edge. These are shortened lands. Their centres
agree with the [Amphenol drawing](https://www.amphenolrf.com/assets/file/4065786470).
The [KiCad STEP model](https://gitlab.com/kicad/libraries/kicad-packages3D/-/blob/master/Connector_Coaxial.3dshapes/SMA_Amphenol_132289_EdgeMount.step)
has a nominal 1.73 mm slot. Confirm finished thickness, solder fillets and
launch performance on a sample before a batch build.

- Reject [SAMZO C41416675, drawing SMAKE165-P093](https://datasheet.lcsc.com/datasheet/pdf/a4815fe50337ab1da667046b5eece8a8.pdf?productCode=C41416675).
  The vertical jack needs a centre hole and four ground holes on a 5.1 mm
  square. J2 has no drills. The 1.6 mm callout measures the metal flange.
- Reject [Adafruit 1865, drawing C2387-001](https://cdn-shop.adafruit.com/product-files/1865/C2387-001_datasheet.pdf)
  on B.2. Its ground tabs extend to ±3.25 mm. The nearest ground pad edges
  are at ±3.50 mm, leaving a gap on both sides. A new footprint would also
  require checking the via fence and enclosure.

Local footprints derive from KiCad 10.0.9 RF_Module:ESP32-S3-WROOM-1,
Connector_Coaxial:SMA_Amphenol_132289_EdgeMount and Package_DFN_QFN:
Texas_RGP0020H_VQFN-20-1EP_4x4mm_P0.5mm_EP2.4x2.4mm_ThermalVias by the
KiCad contributors. Changes include the board keepout, trimmed SMA pads,
silkscreen and U2 thermal pad described above. They retain the
[KiCad licence and exception](https://www.kicad.org/libraries/license/)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
