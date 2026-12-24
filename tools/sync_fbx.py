"""Copy the FBX files exported by the Blender scripts into the addon.

Usage: python tools/sync_fbx.py [export folder]   (default: ../fennek/export next to this repo)
"""
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "fennek" / "export"
DST = ROOT / "Assets" / "Vehicles" / "Wheeled" / "Fennek"
FILES = {
    "Fennek_Body.fbx": "",
    "Fennek_Turret.fbx": "Turret",
    "Fennek_GMW.fbx": "Weapons",
    "Fennek_Wheel.fbx": "VehParts/Wheels",
}

missing = [n for n in FILES if not (SRC / n).is_file()]
if missing:
    sys.exit(f"Not found in {SRC}: {', '.join(missing)}")
for name, sub in FILES.items():
    target = DST / sub / name
    if target.is_file() and filecmp.cmp(SRC / name, target, shallow=False):
        print("unchanged", name)
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / name, target)
    print("copied   ", name)
