# OpenTorquay B.5 · low-cost prototype

[KiCad 10](OpenTorquay.kicad_pro) · [Schematic](OpenTorquay.pdf) ·
[Placement guide](Assembly.pdf) · [1∶1 fit sheet](Fit-check.pdf) · [Parts](BOM.csv)

![Rev B.5 top view](OpenTorquay.png)

The 50 × 46 mm board retains the [B.1 firmware](../../eglo-b1.yaml), ESP32-S3-WROOM-1-N8,
CC1101, USB-C and Adafruit 1865 SMA. All discrete chip passives and the LED
are 0603 or 0805 (imperial). **Local reflow is required for the ESP32 module.**

## Prototype quote

On 25 December 2026 JLCPCB quoted US$34.43 for five boards. The four-layer,
1.6 mm green FR-4 boards with lead-free HASL cost $7.10. Economic top assembly
cost $27.33 including $10.21 in parts, $6.18 in extended part fees, $8.24
setup, $1.55 stencil, $0.24 placement and $0.91 nitrogen reflow.

Use [Partial-BOM](Partial-BOM.csv) and [Partial-CPL](Partial-CPL.csv) with
the matching partial paste export. The factory fits U2 and Y1 only.
Check orientation in the preview before ordering. The optional 39-part
[JLC BOM](JLC-BOM.csv) and [CPL](JLC-CPL.csv) require a different paste
layer and service tier. They were excluded from the quote.

Allow about $11.21 per board for the [41 local placements](Hand-fit.csv),
using the B.4 budget and catalogue unit prices. That gives $18.10 each
or $23.45 with a $5.35 antenna, before shipping, minimum buys, tools,
labour and tax. Check stock and small-quantity pricing separately.

## Local assembly

1. Use a local stencil or controlled paste dispensing for U1. Reflow the hidden
   ground pad and perimeter contacts. Keep previously assembled U2 and Y1
   within their reflow limits. JLCPCB marked U1 Standard-only.
2. Fit J1 (USB4105-GF-A), D1, U3 (AP7361C-33E-13, **avoid the ER pinout**)
   and both switches. Inspect the USB pins for bridges. The alternate
   [USB4105-GF-A-120](https://gct.co/connector/usb4105) has longer shell
   stakes and was excluded from the quote.
3. Sort the small parts by value. Use the placement guide with USB facing down.
   D2's cathode faces left. Check the finished edge fits the 1.75 mm
   [J2 slot](../rev-b3/#fitting-j2) and solder both sides last. Check for
   shorts and use the [B.1 bring-up procedure](../rev-b1/).

## Revision checks

The 12 U1 and five U2 ground drills are now 0.30 mm with 0.60 mm lands.
The solder mask openings follow the nine and four paste windows respectively.
The nominal drill-to-window gap is at least 0.10 mm. Verify mask registration,
hole coverage and solder wetting with the fabricator. The C140 feed enters
from beyond its pad. The C40 and C51 runs are shorter and the Y1 pin 3 to
C101 route is about 1.95 mm. Validate the actual stackup, USB impedance,
crystal frequency, RF match, harmonics, range and regulator temperature on
hardware. The 0603 layout differs from [TI's reference](https://www.ti.com/lit/ds/symlink/cc1101.pdf).

With KiCad 10 libraries configured, run these from this folder. After PCB
edits also refresh the optional 39-part files before using them.

```sh
kicad-cli pcb export pos --format csv --units mm -o positions.csv OpenTorquay.kicad_pcb
uv run --with sexpdata python quote.py /tmp/opentorquay-b5
```

The script checks ERC, DRC, schematic parity, pin assignments, SMA geometry,
positions, ground holes and paste. Upload the ZIP and the two CSV files from
the output folder. Preserve the [footprint credits](../rev-b2/#j2-fit-check).
The [SMA model](make_jack.py) is a simplified envelope.
