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
    "Fennek_FLW.fbx": "Turret",
    "Fennek_A1_Kit.fbx": "Kits",
    "Fennek_A2_Kit.fbx": "Kits",
    "Fennek_Wreck_A2.fbx": "Dst",
    "Fennek_Wreck_JFST.fbx": "Dst",
    "Fennek_Wreck_PI.fbx": "Dst",
    "Fennek_Wreck_PIA2.fbx": "Dst",
    "Fennek_JFST_Kit.fbx": "Kits",
    "Fennek_PI_Kit.fbx": "Kits",
    "Fennek_MG5.fbx": "Weapons",
    "Fennek_Mast.fbx": "Sensor",
    "Fennek_Sensor_BAA2.fbx": "Sensor",
    "Fennek_GMW.fbx": "Weapons",
    "Fennek_MG3.fbx": "Weapons",
    "Fennek_M2.fbx": "Weapons",
    "Fennek_Wreck.fbx": "Dst",
    "Fennek_Cover.fbx": "Cover",
    "Fennek_Cover_Door_L.fbx": "Cover",
    "Fennek_Cover_Door_R.fbx": "Cover",
    "Fennek_Window_Covers.fbx": "Cover",
    "Fennek_Sensor.fbx": "Sensor",
    "Fennek_Tripod.fbx": "Sensor",
    "Fennek_Cable.fbx": "Sensor",
    "Fennek_BoSA.fbx": "Sensor",
    "Fennek_BoSA_Packed.fbx": "Sensor",
    "Fennek_Hook.fbx": "Winch",
    "Fennek_BMS_Screen.fbx": "VehParts",
    "Fennek_Sensor_Screen.fbx": "VehParts",
    "Fennek_Weapon_Screen.fbx": "VehParts",
    "Fennek_Wheel.fbx": "VehParts/Wheels",
    **{f"Fennek_Mirror_{n}_{s}.fbx": "Mirrors" for n in ("Main", "Low") for s in "LR"},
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

# The engine takes opacity from the red channel, so every colour + alpha texture gets its alpha as a greyscale "_A" texture
from PIL import Image  # noqa: E402
for source in sorted((DST / "Data").rglob("*_BCA.tif")):
    if source.name.startswith(("Fennek_Cover_Tropentarn", "Fennek_Cover_Winter")):
        continue      # same cuts as Fennek_Cover_A
    target = source.with_name(source.name.replace("_BCA", "_A"))
    if not target.is_file() or target.stat().st_mtime < source.stat().st_mtime:
        Image.open(source).getchannel("A").convert("RGB").save(target, compression="tiff_lzw")
        print("opacity  ", target.name)
