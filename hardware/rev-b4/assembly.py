"""Verify B.4 package sizes and produce the partial-assembly purchasing files."""
import csv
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
hand = []
for fp in fields(board, "footprint"):
    props = {p[1]: p[2] for p in fields(fp, "property")}
    ref = props.get("Reference")
    if not ref:
        assert fp[1].startswith("MountingHole")
        continue
    assert ref not in seen
    seen.add(ref)
    part = parts[ref]
    assert (fp[1], props["Value"]) == (part["Footprint"], part["Value"]), ref
    if ref.startswith(("R", "C", "L")) or ref == "D2":
        assert any(size in fp[1] for size in ("_0603_1608Metric", "_0805_2012Metric")), ref
        pads = [p for p in fields(fp, "pad") if p[1]]
        assert len(pads) == 2 and all(min(fields(p, "size")[0][1:]) >= .75 for p in pads), ref
        hand.append(part)
assert seen == parts.keys()
factory = {"U1", "U2", "U3", "D1", "J1", "SW1", "SW2", "Y1"}
hand.append(parts["J2"])
assert factory == seen - {p["Ref"] for p in hand}
# These three hand-fit part numbers have no confirmed JLC match.
manual_source = {"J1", "SW1", "SW2"}
placements = read("JLC-CPL.csv")
selected = [p for p in placements if p["Designator"] in factory]
assert {p["Designator"] for p in selected} == factory - manual_source
order = []
for ref in sorted(factory):
    p = parts[ref]
    assert p["Code"] or ref in manual_source
    order.append({"Comment": p["MPN"], "Designator": ref,
                  "Footprint": p["Footprint"].split(":")[-1], "LCSC Part #": p["Code"]})
# Include coordinates for quote review even when sourcing is unresolved.
for p in read("positions.csv"):
    if p["Ref"] in manual_source:
        selected.append({"Designator": p["Ref"], "Mid X": p["PosX"] + "mm",
                         "Mid Y": p["PosY"] + "mm", "Layer": "Top",
                         "Rotation": float(p["Rot"]) % 360})
assert len(selected) == len(factory) and {p["Designator"] for p in selected} == factory
write("Partial-BOM.csv", order)
write("Partial-CPL.csv", selected)
write("Hand-fit.csv", sorted(hand, key=lambda p: (p["Value"], p["Ref"])))
print(f"{len(hand)-1} chip parts meet size floor. {len(factory)} factory, {len(hand)} hand fit.")
