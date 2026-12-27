"""Check the B.8 J2 land pattern against nominal connector envelopes in mm.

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
    assert part["MPN"] == "SMA-KE-P902" and jack[1] == part["Footprint"]
    edge, = (r for r in fields(board, "gr_rect") if field(r, "layer")[0] == "Edge.Cuts")
    x, y, *angle = field(jack, "at")
    assert not angle or angle == [0]
    right, bottom = field(edge, "end")
    assert field(edge, "start")[1] < y - 5 and y + 5 < bottom
    slot = 1.73  # DreamLNK nominal
    thickness = field(field(board, "general"), "thickness")[0]
    assert thickness < slot
    assert field(jack, "model")[0] == "${KIPRJMOD}/OpenTorquay.pretty/SMA-KE-P902.step"
    assert (ROOT / "OpenTorquay.pretty/SMA-KE-P902.step").is_file()
    assert isclose(right - x, 2.54)
    lands = set()
    pads = fields(jack, "pad")
    library = loads((ROOT / "OpenTorquay.pretty/SMA-KE-P902.kicad_mod").read_text())
    def geometry(fp):
        return sorted((p[1], field(p, "at"), field(p, "size"), field(p, "layers"))
                      for p in fields(fp, "pad"))
    assert geometry(jack) == geometry(library)
    assert len(pads) == 5
    for pad in pads:
        dx, dy, rotation = field(pad, "at")
        assert rotation == 90 and str(pad[3]) == "rect"
        width, length = field(pad, "size")
        layers = field(pad, "layers")
        side, = (layer[0] for layer in layers if layer.endswith(".Cu"))
        assert set(layers) == {side + ".Cu", side + ".Mask"}
        lands.add((side, dy))
        setback = right - x - dx - length / 2
        assert isclose(setback, 0.55) and isclose(length, 4.65 if pad[1] == "2" else 3.0)
        if pad[1] == "2":
            assert field(pad, "net") == ["/GND"]
            # P902 nominal and provisional wide CON-SMA-EDGE end view.
            for centre in (4.24, 4.255):
                assert abs(abs(dy) - centre) + 0.51 < width / 2
            assert length + setback > 4.75
        else:
            assert pad[1] == "1" and field(pad, "net") == ["/ANT"]
            assert abs(dy) + 0.38 < width / 2 and length + setback > 2.50
        for via in fields(board, "via"):
            vx, vy = field(via, "at")
            ax = max(abs(vx - x - dx) - length / 2, 0)
            ay = max(abs(vy - y - dy) - width / 2, 0)
            assert (ax**2 + ay**2)**0.5 > field(via, "size")[0] / 2
    assert lands == {("F", 0), ("F", -4.24), ("F", 4.24), ("B", -4.24), ("B", 4.24)}
    print(f"P902 lands and via clearances passed. Nominal slot allowance {slot-thickness:.2f} mm")


if __name__ == "__main__":
    check()
