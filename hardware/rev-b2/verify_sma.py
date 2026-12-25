"""Check the B.2 J2 land pattern against nominal connector envelopes in mm.

Run with uv run --with sexpdata python verify_sma.py. See README for drawings.
These checks establish planar overlap, not solderability or RF performance.
"""
import csv
from math import isclose
from pathlib import Path

from sexpdata import loads

ROOT = Path(__file__).parent


def fields(obj, key):
    return [x for x in obj if isinstance(x, list) and str(x[0]) == key]


def field(obj, key):
    item, = fields(obj, key)
    return item[1:]


def check():
    board = loads((ROOT / "OpenTorquay.kicad_pcb").read_text())
    jack, = (f for f in fields(board, "footprint")
             if any(p[1:3] == ["Reference", "J2"] for p in fields(f, "property")))
    with (ROOT / "BOM.csv").open() as file:
        part, = (r for r in csv.DictReader(file) if r["Ref"] == "J2")
    assert part["MPN"] == "132289" and jack[1] == part["Footprint"]
    edge, = (r for r in fields(board, "gr_rect") if field(r, "layer")[0] == "Edge.Cuts")
    x, y, *angle = field(jack, "at")
    assert not angle or angle == [0]
    right, bottom = field(edge, "end")
    assert field(edge, "start")[1] < y - 5 and y + 5 < bottom
    gap = 1.73 - field(field(board, "general"), "thickness")[0]
    assert gap > 0, "Board too thick for nominal KiCad 132289 model"

    # SAMZO SMAKE165-P093 needs five plated holes on a 5.1 mm square.
    pads = fields(jack, "pad")
    assert len(pads) == 5 and all(str(p[2]) == "smd" for p in pads)
    print("REJECT SAMZO C41416675: zero J2 drills, five required")
    lands = set()
    for pad in pads:
        dx, dy, rotation = field(pad, "at")
        assert rotation == 90 and str(pad[3]) == "rect"
        width, length = field(pad, "size")
        layers = field(pad, "layers")
        side, = (layer[0] for layer in layers if layer.endswith(".Cu"))
        assert side + ".Mask" in layers
        lands.add((side, dy))
        setback = right - x - dx - length / 2
        assert isclose(setback, 0.6) and isclose(length, 4.48)
        assert isclose(width, 1.5)
        # 132289 STEP: 1.02 mm ground tabs and 0.76 mm RF contact.
        if pad[1] == "2":
            assert field(pad, "net") == ["/GND"]
            inner, outer = abs(dy) - width / 2, abs(dy) + width / 2
            assert inner <= 3.74 and outer >= 4.76
            # C2387-001 has 1 mm tabs flush with the 6.5 mm body.
            assert inner > 6.5 / 2, "Re-evaluate Adafruit tab overlap"
        else:
            assert pad[1] == "1" and field(pad, "net") == ["/ANT"]
            assert abs(dy) + 0.38 <= width / 2
    assert lands == {("F", 0), ("F", -4.25), ("F", 4.25), ("B", -4.25), ("B", 4.25)}
    print("REJECT Adafruit 1865: 0.25 mm lateral gap to each ground land")
    print(f"PASS 132289 nominal geometry: {gap:.2f} mm slot allowance")


if __name__ == "__main__":
    check()
