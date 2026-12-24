# Carrier board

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

Leave TX disconnected for the receive-only listener. There's no PCB release yet.
Future revisions should include editable schematics, layout, BOM and fabrication outputs.
