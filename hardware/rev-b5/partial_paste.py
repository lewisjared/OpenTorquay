"""Export a front paste layer for only the selected factory placements."""
import csv
import subprocess
import sys
from pathlib import Path

from sexpdata import dumps, loads

root = Path(__file__).parent
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
with (root / "Hand-fit.csv").open() as source:
    hand = {part["Ref"] for part in csv.DictReader(source)}
board = loads((root / "OpenTorquay.kicad_pcb").read_text())


def items(obj, name):
    return [v for v in obj if isinstance(v, list) and str(v[0]) == name]


for fp in items(board, "footprint"):
    if any(p[1] == "Reference" and p[2] in hand for p in items(fp, "property")):
        for pad in items(fp, "pad"):
            for layers in items(pad, "layers"):
                if "F.Paste" in layers:
                    layers.remove("F.Paste")

tmp = out / "Partial.kicad_pcb"
tmp.write_text(dumps(board))
subprocess.run([sys.argv[2], "pcb", "export", "gerbers", "-l", "F.Paste",
                "-o", str(out), str(tmp)], check=True)
