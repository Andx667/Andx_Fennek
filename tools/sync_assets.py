"""Copy exported models, lamp surfaces and textures into the addon.

Usage: python tools/sync_assets.py [export folder]   (default: ../fennek/export next to this repo)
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
    "Fennek_MG3.fbx": "Weapons",
    "Fennek_M2.fbx": "Weapons",
    "Fennek_Wreck.fbx": "Dst",
    "Fennek_Cover.fbx": "Cover",
    "Fennek_Cover_Door_L.fbx": "Cover",
    "Fennek_Cover_Door_R.fbx": "Cover",
    "Fennek_Sensor.fbx": "Sensor",
    "Fennek_Tripod.fbx": "Sensor",
    "Fennek_Cable.fbx": "Sensor",
    "Fennek_Hook.fbx": "Winch",
    "Fennek_Wheel.fbx": "VehParts/Wheels",
}
FOLDERS = {"Lights": ("*.fbx", "Lights"), "Textures": ("*.tif", "Data"), "Textures/Signs": ("*.tif", "Data/Signs")}

missing = [n for n in FILES if not (SRC / n).is_file()]
if missing:
    sys.exit(f"Not found in {SRC}: {', '.join(missing)}")
jobs = [(SRC / name, DST / sub / name) for name, sub in FILES.items()]
for folder, (pattern, sub) in FOLDERS.items():
    jobs += [(f, DST / sub / f.name) for f in sorted((SRC / folder).glob(pattern))]
for source, target in jobs:
    if target.is_file() and filecmp.cmp(source, target, shallow=False):
        print("unchanged", target.name)
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    print("copied   ", target.name)
