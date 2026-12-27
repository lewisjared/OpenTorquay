"""Generate and check the reduced assembly JLCPCB upload set using KiCad 10."""
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
kicad = sys.argv[2] if len(sys.argv) > 2 else "kicad-cli"
board = root / "OpenTorquay.kicad_pcb"


def run(*args):
    subprocess.run(args, check=True, cwd=root)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    fab = work / "fab"
    fab.mkdir()
    run(kicad, "sch", "erc", "--exit-code-violations", "-o", out / "ERC.txt",
        board.with_suffix(".kicad_sch"))
    run(kicad, "pcb", "drc", "--exit-code-violations", "--refill-zones",
        "--schematic-parity", "-o", out / "DRC.txt", board)
    for script in ("verify_pins.py", "verify_sma.py", "assembly.py"):
        run(sys.executable, script)
    run(kicad, "pcb", "export", "gerbers", "-o", str(fab) + "/",
        "-l", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts", board)
    run(kicad, "pcb", "export", "drill", "-o", str(fab) + "/", board)
    run(sys.executable, "partial_paste.py", work, kicad)
    paste = work / "Partial-F_Paste.gtp"
    refs = set(re.findall(r"%TO.C,([^*]+)\*", paste.read_text()))
    assert len(refs) == 27 and paste.read_text().count("D03*") == 117
    shutil.copyfile(paste, fab / "OpenTorquay-F_Paste.gtp")
    drill = (fab / "OpenTorquay.drl").read_text()
    assert min(map(float, re.findall(r"^T\d+C([\d.]+)", drill, re.M))) >= 0.30
    files = [f for f in fab.iterdir() if f.suffix != ".gbrjob"]
    assert len(files) == 10 and {f.suffix for f in files} == {
        ".gtl", ".g1", ".g2", ".gbl", ".gts", ".gbs", ".gto", ".gtp", ".gm1", ".drl"}
    for name in ("JLC-BOM.csv", "JLC-CPL.csv"):
        with (root / name).open() as source:
            assert sorted(r for row in csv.DictReader(source) for r in row["Designator"].split(",")) == sorted(refs)
        shutil.copyfile(root / name, out / name)
    shutil.copyfile(root / "Hand-fit.csv", out / "Hand-fit.csv")
    with ZipFile(out / "OpenTorquay-B8.zip", "w", ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.name)
