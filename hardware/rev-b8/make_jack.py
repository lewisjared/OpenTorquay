"""Nominal mechanical envelope per DreamLNK SMA-KE-P902 drawing.
Run with uv run --python 3.12 --with cadquery python make_jack.py.
The axis is +X and the top PCB surface is Z=0. Thread crests only.
"""
from pathlib import Path
import cadquery as cq

edge = 2.54


def cylinder(x, radius, length):
    return cq.Workplane("YZ", origin=(edge + x, 0, 0.38)).circle(radius).extrude(length)


shell = cq.Workplane("XY").box(1.9, 9.5, 7.9).translate((edge + .95, 0, -.18))
shell = shell.union(cylinder(1.9, 2.65, 2.63)).union(cylinder(4.53, 3.175, 5))
shell = shell.cut(cylinder(6, 2.1, 4))
for y in (-4.24, 4.24):
    for z, height in ((.51, 1.02), (-2.655, 1.85)):
        tab = cq.Workplane("XY").box(4.75, 1.02, height)
        shell = shell.union(tab.translate((edge - 2.375, y, z)))
shell = shell.union(cylinder(-2.50, .38, 2.50))
out = Path(__file__).parent / "OpenTorquay.pretty" / "SMA-KE-P902.step"
cq.exporters.export(shell, str(out))
out.write_text("".join(line.rstrip() + "\n" for line in out.read_text().splitlines()))
