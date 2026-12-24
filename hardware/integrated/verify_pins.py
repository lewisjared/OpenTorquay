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
    "GND": "J2.1 U1.1 U1.15 U1.38 U1.39 U3.2 U2.1 J1.SH J1.A1 J1.A12 J1.B1 J1.B12 D1.2 R1.1 R2.2",
    "3V3": "U1.2 U3.3 U2.4 U2.16 J2.2",
    "VBUS": "J1.A4 J1.A9 J1.B4 J1.B9 U3.1 D1.5",
    "CC1": "J1.A5 R1.2",
    "CC2": "J1.B5 R2.1",
    "DP": "J1.A6 J1.B6 D1.3 D1.4 U2.5",
    "DM": "J1.A7 J1.B7 D1.1 D1.6 U2.6",
    "TX_DATA": "U1.28 J2.3",
    "CS": "U1.33 J2.4",
    "SCK": "U1.30 J2.5",
    "MOSI": "U1.37 J2.6",
    "MISO": "U1.31 J2.7",
    "RX_DATA": "U1.36 J2.8",
    "EN": "U1.3 Q1.3 SW1.1 R3.2 C2.1",
    "BOOT": "U1.25 Q2.3 SW2.1 R4.2",
    "RXD": "U1.34 U2.2",
    "TXD": "U1.35 U2.3",
    "RTS": "U2.14 Q1.2 R6.1",
    "DTR": "U2.13 Q2.2 R5.1",
}
for net, group in expected.items():
    for key in group.split():
        assert pins[key] == "/" + net, (key, net)
assert pins["U1.14"].startswith("unconnected-")
print(f"{len(expected)} pin groups passed")
