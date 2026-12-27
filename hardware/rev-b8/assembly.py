"""Verify B.8 package sizes and produce the partial-assembly purchasing files."""
import csv
import math
from pathlib import Path

from sexpdata import loads

ROOT = Path(__file__).parent


def read(name):
    with (ROOT / name).open() as source:
        return list(csv.DictReader(source))


def write(name, rows):
    with (ROOT / name).open("w") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def fields(obj, key):
    return [f for f in obj if isinstance(f, list) and str(f[0]) == key]


board = loads((ROOT / "OpenTorquay.kicad_pcb").read_text())
parts = {p["Ref"]: p for p in read("BOM.csv")}
seen = set()
positions = {p["Ref"]: p for p in read("positions.csv")}
for fp in fields(board, "footprint"):
    props = {p[1]: p[2] for p in fields(fp, "property")}
    ref = props.get("Reference")
    if not ref:
        assert fp[1].startswith("MountingHole")
        continue
    assert ref not in seen
    seen.add(ref)
    if ref in positions:
        pos = positions[ref]
        at = fields(fp, "at")[0]
        assert (float(pos["PosX"]), -float(pos["PosY"])) == tuple(at[1:3]), ref
        assert pos["Side"] == ("bottom" if ref == "R9" else "top") and float(pos["Rot"]) % 360 == (at[3:] or [0])[0] % 360, ref
    if ref in ("U1", "U2"):
        pads = fields(fp, "pad")
        holes = [p for p in pads if fields(p, "drill")]
        apertures = [p for p in pads if not p[1] and "F.Paste" in fields(p, "layers")[0]]
        assert (len(holes), len(apertures)) == ((4, 9) if ref == "U1" else (5, 4))
        for hole in holes:
            assert fields(hole, "net")[0][1] == "/GND"
            assert fields(hole, "drill")[0][1] == 0.30
            assert min(fields(hole, "size")[0][1:]) >= 0.60
            assert "F.Mask" not in fields(hole, "layers")[0]
            x, y = fields(hole, "at")[0][1:3]
            for aperture in apertures:
                assert "F.Mask" in fields(aperture, "layers")[0]
                u, v = fields(aperture, "at")[0][1:3]
                w, h = fields(aperture, "size")[0][1:3]
                # Distance to the bounding box conservatively includes rounded corners.
                gap = math.hypot(max(abs(x-u)-w/2, 0), max(abs(y-v)-h/2, 0))
                assert gap >= 0.15 + 0.10 - 1e-6, (ref, x, y, gap)
    part = parts[ref]
    assert (fp[1], props["Value"]) == (part["Footprint"], part["Value"]), ref
    if ref.startswith(("R", "C", "L")) or ref == "D2":
        assert any(size in fp[1] for size in ("_0603_1608Metric", "_0805_2012Metric")), ref
        pads = [p for p in fields(fp, "pad") if p[1]]
        assert len(pads) == 2 and all(min(fields(p, "size")[0][1:]) >= .75 for p in pads), ref

assert seen == parts.keys()
assert all(fields(v, "drill")[0][1] >= 0.30 for v in fields(board, "via"))
factory = {ref for ref in seen if parts[ref]["Class"] == "base"} | {"U1", "U2", "D1", "Y1"}
assert len(factory) == 27 and len(seen - factory) == 18
hand = [parts[r] for r in sorted(seen - factory)]
assert set(positions) == seen - {"J2"}
selected = []
order = []
for ref in sorted(factory):
    p = parts[ref]
    assert p["Code"]
    order.append({"Comment": p["MPN"], "Designator": ref,
                  "Footprint": p["Footprint"].split(":")[-1], "LCSC Part #": p["Code"]})
    pos = positions[ref]
    # JLCONE C6034714 locates U1 by its pad rows, not the module outline.
    # KiCad local Y increases downwards, exported position Y increases upwards.
    y = float(pos["PosY"])
    rotation = float(pos["Rot"])
    if ref == "U1":
        assert rotation == 0 and p["Code"] == "C6034714"
        y -= (-5.26 + 11.25) / 2
    if ref == "D1":
        assert rotation == 90 and p["Code"] == "C7519"
        rotation -= 90  # JLC pin 1 at lower left at zero degrees
    selected.append({"Designator": ref, "Mid X": pos["PosX"] + "mm",
                     "Mid Y": f"{y:.6f}mm", "Layer": "Top",
                     "Rotation": rotation % 360})
grouped = {}
for row in order:
    code = row["LCSC Part #"]
    if code in grouped:
        assert grouped[code]["Comment"] == row["Comment"]
        grouped[code]["Designator"] += "," + row["Designator"]
    else:
        grouped[code] = row
write("JLC-BOM.csv", list(grouped.values()))
write("JLC-CPL.csv", selected)
write("Hand-fit.csv", sorted(hand, key=lambda p: (p["Value"], p["Ref"])))
print(f"{len(factory)} factory, {len(hand)} local placements.")
