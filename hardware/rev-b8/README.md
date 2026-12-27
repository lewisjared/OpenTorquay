# OpenTorquay B.8 · ESP32-C6 prototype

[KiCad 10](OpenTorquay.kicad_pro) · [Schematic](OpenTorquay.pdf) ·
[Placement guide](Assembly.pdf) · [1∶1 fit sheet](Fit-check.pdf) · [Parts](BOM.csv)

![Top view with both connectors installed](OpenTorquay.png)

This untested 50 × 46 mm four-layer board uses the ESP32-C6-WROOM-1-N4
with 4 MB flash. Allow another 6.05 mm beyond the top edge for its Wi-Fi
antenna. Keep metal clear of the antenna. The separate SMA jack serves
the onboard CC1101 at 433.92 MHz. Chip passives and the LED are 0603 or 0805.

## J2 sourcing and fit

Use [DreamLNK SMA-KE-P902, C914557](https://www.lcsc.com/product-detail/C914557.html).
The [drawing](https://datasheet.lcsc.com/datasheet/pdf/05c07b98880941b5c16d96057ab89896.pdf)
gives a 9.50 mm flange, 1.02 mm tabs and 1.73 mm slot. Ground lands centre
at ±4.24 mm. All pads start 0.55 mm in from the edge. Ground lands extend
5.20 mm inward for 4.75 mm tabs. The 3.00 mm signal land overlaps the
2.50 mm centre pin by 1.95 mm. Dry fit before soldering. A finished
board thicker than the slot will not fit. Use only the specified P902.
The RF Solutions drawing has conflicting dimensions.

## B.8 fabrication

Select [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), 1.6 mm,
lead-free HASL, top signal / In1 ground / In2 power / bottom signal.
The KiCad dielectric and copper thicknesses follow JLC's nominal table.
Mask thickness is an allowance to reach 1.60 mm. Confirm the actual stack
with the fabricator. Preserve the continuous reference plane under the
0.32 mm feed. Measure the match before changing the RF capacitor values.

Order five PCBs, two with economic top assembly. Confirm JLC can clear
the 6.05 mm overhang with side rails or a routed gap. Verify D1 pin 1
against USB VBUS and ground, U1 and U2 pin 1, Y1 orientation and D2 cathode
in the placement preview. Never reuse the B.7 upload. Check M3 head
clearance and use the B.8 hole locations for the enclosure.

## Assembly

Run the following from the repository root with KiCad 10 on PATH.

```sh
uv run --with sexpdata python hardware/rev-b8/quote.py .local/b8-quote
```

Upload the generated ZIP, JLC-BOM.csv and JLC-CPL.csv together.
The JLC-specific CPL shifts U1 south 2.995 mm from the KiCad body centre
to the midpoint of its pad rows and sets D1 to 0° for C7519. These corrections
match the JLCONE preview. Do not apply them twice. Check D1 pin 1 at lower
left and the U1 antenna overhang in the final production placement review.
 The top
stencil covers 27 placements, including the module, radio, crystal and USB protection.
Fit the [18 remaining parts](Hand-fit.csv) locally, starting with the RF passives. Check the fine-pitch USB-C contacts
under magnification and solder both sides of the SMA shell. Confirm the
1.6 mm board fits the jack before committing to a batch.

Solder 1 kΩ R9 on the [underside](Underside.pdf) first. J1 uses the
[GT-USB-9010A](https://www.lcsc.com/product-detail/C27636760.html)
on the matching USB4105 pattern. J1 shield and U3 ground use thermal
relief. Preheat as needed for the SMA ground tabs. Check VBUS to GND
for shorts with USB disconnected. C2 is factory supplied as C15849.
Use C128624 only for the fully hand-built alternative.

Before ordering, review the placement preview for module alignment, U2 pin 1,
LED polarity. Check antenna overhang and panel clearance
with the assembler. The RF match, USB signal integrity, thermal performance
and radio range still need bench testing.

## Firmware

Use [eglo-b8.yaml](../../eglo-b8.yaml) with the [bridge files](../../README.md)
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
