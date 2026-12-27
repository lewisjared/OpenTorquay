"""Check board pins independently of schematic parity."""

from sexpdata import loads
from pathlib import Path


def tags(o, t):
    return [i for i in o if isinstance(i, list) and str(i[0]) == t]


b = loads(Path(__file__).with_name("OpenTorquay.kicad_pcb").read_text())
pins = {}
for f in tags(b, "footprint"):
    r = tags(f, "property")[0][2]
    for p in tags(f, "pad"):
        if p[1]:
            pins[r + "." + p[1]] = tags(p, "net")[0][1]
expected = {
    "GND": "J2.2 U1.1 U1.28 U1.29 U3.2 U2.16 U2.19 U2.21 J1.SH J1.A1 J1.A12 J1.B1 J1.B12 D1.2 R1.1 R2.2 Y1.2 Y1.4 C51.2 R171.2 C124.2 C131.2 C122.2 C123.2 C81.2 C101.2 SW1.2 SW2.2 D2.1 C2.2 C6.2",
    "3V3": "U1.2 U3.3 U2.4 U2.9 U2.11 U2.14 U2.15 U2.18 R3.1 R4.2 R7.1 R8.2",
    "VBUS": "J1.A4 J1.A9 J1.B4 J1.B9 U3.1 D1.5 C6.1",
    "CC1": "J1.A5 R1.2",
    "CC2": "J1.B5 R2.1",
    "DP": "J1.A6 J1.B6 D1.3 D1.4 R6.1",
    "DM": "J1.A7 J1.B7 D1.1 D1.6 R5.1",
    "USB_N": "U1.13 R5.2",
    "USB_P": "U1.14 R6.2",
    "TX_DATA": "R9.1 U2.6",
    "TX_GPIO": "U1.20 R9.2",
    "CS": "U1.19 U2.7",
    "SCK": "U1.16 U2.1",
    "MOSI": "U1.18 U2.20",
    "MISO": "U1.17 U2.2",
    "RX_DATA": "U1.26 U2.3",
    "EN": "U1.3 SW1.1 R3.2 C2.1",
    "BOOT": "U1.15 SW2.1 R4.1",
    "STRAP8": "U1.10 R8.1",
    "DC": "U2.5 C51.1",
    "BIAS": "U2.17 R171.1",
    "X1": "U2.8 Y1.1 C81.1",
    "X2": "U2.10 Y1.3 C101.1",
    "RF_P": "U2.12 C121.1 L121.1",
    "RF_N": "U2.13 C131.1 L131.1",
    "RET": "L121.2 C124.1",
    "BAL": "C121.2 L131.2 L122.1",
    "LP1": "L122.2 C122.1 L123.1",
    "LP2": "L123.2 C123.1 C125.1",
    "ANT": "C125.2 J2.1",
    "LED_A": "D2.2 R7.2",
}
for cap in (1, 3, 7, 8, 40, 90, 110, 140, 150, 180):
    expected["3V3"] += f" C{cap}.1"
    expected["GND"] += f" C{cap}.2"
actual = {key: value for key, value in pins.items() if value.startswith("/")}
wanted = {key: "/" + net for net, group in expected.items() for key in group.split()}
assert wanted == actual, set(wanted.items()) ^ set(actual.items())
for via in tags(b, "via"):
    assert tags(via, "net")[0][1] not in ("/DM", "/DP", "/USB_N", "/USB_P")
print(f"{len(wanted)} pin assignments passed, no USB signal vias")
