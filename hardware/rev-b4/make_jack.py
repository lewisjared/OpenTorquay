"""Nominal mechanical envelope per Adafruit 1865 drawing C2387-001.
Run with uv run --python 3.12 --with cadquery python make_jack.py.
The axis is +X and the top PCB surface is Z=0. Thread crests only.
"""
from pathlib import Path
import cadquery as cq

edge = 2.54


def cylinder(x, radius, length):
    return cq.Workplane("YZ", origin=(edge + x, 0, 0.5)).circle(radius).extrude(length)


shell = cq.Workplane("XY").box(1.8, 6.5, 6.5).translate((edge + .9, 0, .5))
shell = shell.union(cylinder(1.8, 2.65, 2.7)).union(cylinder(4.5, 3.175, 5))
shell = shell.cut(cylinder(6, 2.1, 4))
for y in (-2.75, 2.75):
    for z, height in ((.65, 1.3), (-2.25, 1)):
        tab = cq.Workplane("XY").box(3.9, 1, height)
        shell = shell.union(tab.translate((edge - 1.95, y, z)))
shell = shell.union(cylinder(-3.8, .4, 3.8))
out = Path(__file__).parent / "OpenTorquay.pretty" / "SMA-1865.step"
cq.exporters.export(shell, str(out))
out.write_text("".join(line.rstrip() + "\n" for line in out.read_text().splitlines()))
