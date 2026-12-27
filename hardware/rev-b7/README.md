# OpenTorquay B.7 · ESP32-C6 prototype

[KiCad 10](OpenTorquay.kicad_pro) · [Schematic](OpenTorquay.pdf) ·
[Placement guide](Assembly.pdf) · [1∶1 fit sheet](Fit-check.pdf) · [Parts](BOM.csv)

![Top view with both connectors installed](OpenTorquay.png)

This untested 50 × 46 mm four-layer board uses the ESP32-C6-WROOM-1-N4
with 4 MB flash. Allow another 6.05 mm beyond the top edge for its Wi-Fi
antenna. Keep metal clear of the antenna. The separate SMA jack serves
the onboard CC1101 at 433.92 MHz. Chip passives and the LED are 0603 or 0805.

## J2 sourcing and fit

Use [DreamLNK SMA-KE-P902, C914557](https://www.lcsc.com/product-detail/C914557.html).
The [drawing](https://datasheet.lcsc.com/datasheet/pdf/05c07b98880941b5c16d96057ab79896.pdf)
gives a 9.50 mm flange, 1.02 mm tabs and 1.77 mm slot. Ground lands centre
at ±4.24 mm. All five lands start 0.55 mm from the edge and extend 5.20 mm
inward, leaving 0.45 mm beyond the nominal pins. The nominal STEP omits
thread detail. Check the finished board fits the slot and the antenna mates
before soldering. Use the B.7 Gerbers. B.6 has narrower ground spacing.

[RF Solutions CON-SMA-EDGE](https://www.digikey.com.au/en/products/detail/rf-solutions/CON-SMA-EDGE/17374387)
is a **candidate only**. Its [drawing, page 2](https://www.rfsolutions.co.uk/content/download-files/CON-SMA-EDGE-6-DATASHEET.pdf)
shows both 6.35 and 9.53 mm widths. Verify the actual wide version has
8.51 mm ground centre spacing, a slot wider than the finished board and
a centre socket. Dry fit on the 1∶1 print before buying boards. Reject
the narrow version and reverse polarity variants.

## Assembly

Run the following from the repository root with KiCad 10 on PATH.

```sh
uv run --with sexpdata python hardware/rev-b7/quote.py .local/b7-quote
```

Upload the generated ZIP, JLC-BOM.csv and JLC-CPL.csv together. The top
stencil covers 27 placements, including the module, radio, crystal and USB protection.
Fit the [17 remaining parts](Hand-fit.csv) locally, starting with the RF passives. Check the fine-pitch USB-C contacts
under magnification and solder both sides of the SMA shell. Confirm the
1.6 mm board fits the jack before committing to a batch.

Before ordering, review the placement preview for module alignment, U2 pin 1,
the regulator tab and LED polarity. Check antenna overhang and panel clearance
with the assembler. The RF match, USB signal integrity, thermal performance
and radio range still need bench testing.

## Firmware

Use [eglo-b6.yaml](../../eglo-b6.yaml) with the [bridge files](../../README.md)
and your own secrets. Check 3.3 V before programming. Hold BOOT, tap RESET
and release BOOT for USB download mode. R8 holds GPIO8 high while BOOT
pulls GPIO9 low. USB D− and D+ use GPIO12 and GPIO13.

SCK, MISO, MOSI and CS use GPIO18 through GPIO21 respectively. GDO0 goes to
GPIO22 for transmit and GDO2 to GPIO3 for receive. Fit a 433 MHz antenna
before transmitting. The earlier S3 firmware uses a different pin map.

## Design sources

The [Espressif footprint and STEP model](https://github.com/espressif/kicad-libraries)
use the [library licence](OpenTorquay.pretty/LICENSE.md). The adapted footprint
centres the origin on the module and uses nine exposed windows over a common
ground land with four tented 0.30 mm drills. The antenna rule area lives
on the board. See [Espressif's land pattern, figure 11-1](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf).
