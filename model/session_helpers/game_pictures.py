"""In-game pictures for the guide and the Workshop page, all on Arland in clear weather.

  python game_pictures.py OUT_FOLDER [name ...]     without names: all of them

Start the Workbench freshly first (tools/workbench.py start); set REFORGER_TOOLS and REFORGER_GAME if it is not in the
default Steam folder. Opening the world a second time in the same session crashes the Workbench, so the script only opens it
if no game is running. Needs Pillow and pwsh, and finds TTT_Fennek next to the folder "fennek".
"""
import math
import re
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent / "TTT_Fennek"
sys.path.insert(0, str(ROOT / "tools"))
import workbench as wb

OUT = Path(sys.argv[1]).resolve()
RAW = OUT / "raw"
FIELD, HILL = "2960 1640", "2950 1560"
FRONT = "4.8 1.7 7.3 0 1.5 0.2 35"
TARGET = "{33AB44A084BAA0CD}Prefabs/Vehicles/Wheeled/M998/M1025_base.et"


def t(cmd, arg="", wait=0.0):
    result = wb.tool(cmd, arg, 200)
    time.sleep(wait)
    return result


def ps(script, *args):
    return subprocess.run(["pwsh", "-NoProfile", "-File", str(HERE / script), *map(str, args)], capture_output=True, text=True).stdout


def shot(name):
    """The game picture without any user interface"""
    file = wb.PROFILE / "profile" / f"fennek_{name}.png"
    file.unlink(missing_ok=True)
    t("shot", file.stem)
    size, end = -1, time.time() + 30
    while time.time() < end:
        time.sleep(0.4)
        now = file.stat().st_size if file.exists() else -1
        if now > 0 and now == size:
            break
        if now < 0 and end - time.time() < 20:
            t("shot", file.stem, 1)      # sometimes a picture is lost
        size = now
    image = Image.open(file).convert("RGB")
    image.save(RAW / f"{name}.png")
    file.unlink()
    return image


def window():
    """The whole World Editor window: the reticle and the menus are only visible here"""
    for old in RAW.glob("win*.png"):
        old.unlink()
    ps("win.ps1", RAW / "win")
    return max((Image.open(f).convert("RGB") for f in RAW.glob("win*.png")), key=lambda i: i.width)


def save(image, name, w=1920, h=1080, y=0.5):
    k = min(image.width / w, image.height / h)
    a, b = int(w * k), int(h * k)
    x0, y0 = (image.width - a) // 2, int((image.height - b) * y)
    image.crop((x0, y0, x0 + a, y0 + b)).resize((w, h), Image.LANCZOS).save(OUT / f"{name}.jpg", quality=88, optimize=True, progressive=True)


def put(variant, place):
    prefab = f"Prefabs/Vehicles/Wheeled/Fennek/{variant}.et"
    guid = re.search(r"\{[0-9A-F]{16}\}", (ROOT / f"{prefab}.meta").read_text()).group(0)
    t("spawn", f"{guid}{prefab} {place}", 0.5)
    t("drive", "1 0 0 1", 2)      # wakes the physics, otherwise the vehicle hovers


def sit(place, seat):
    """The player sits in a 1A2. The Game Master opens again whenever the player's old soldier is deleted, so close it"""
    put("Fennek_1A2", place)
    t("crew", str(seat), 3)
    t("me")
    for _ in range(5):
        time.sleep(2.5)
        if "SCR_ManualCamera" not in t("me"):
            return
        t("press", "EditorToggle 1", 0.4)
        t("press")
    sys.exit("the Game Master does not close")


def outside(variant, place, camera, wait=0.0):
    put(variant, place)
    if wait:
        t("signal", "Fennek_Mast_Lift 1", wait)
    t("cam", camera, 4)      # the brightness adapts slowly after a view from inside


def nato():
    outside("Fennek_1A1", f"{FIELD} 160", FRONT)
    image = shot("nato")
    save(image, "01_nato", y=0.42)
    save(image, "preview", y=0.42)


def mast():
    outside("Fennek_1A1", f"{FIELD} 60", "5.2 2.4 -6.8 0 2.05 0 40", 7)
    save(shot("mast"), "02_mast", y=0.55)


def cover():
    outside("Fennek_1A1_cover", f"{HILL} 200", FRONT)
    save(shot("cover"), "09_camouflage_cover", y=0.4)


def foliage():
    """Guide pictures, and the Game Master previews (.tif) of the versions with leaves or conifer: the branches only exist in the game"""
    for kind in ("leaves", "conifer"):
        for version in ("1A1", "1A2", "JFST", "Pionier", "Pionier_1A2"):
            name = f"Fennek_{version}_{kind}"
            outside(name, f"{FIELD} 180", "-4.6 1.9 7.0 -0.1 1.25 0 38" if "1A2" in version else "-4.6 1.9 7.0 -0.1 1.15 0 36")
            image = shot(name)
            top = int((image.height - image.width * 9 // 16) * 0.5)
            image.crop((0, top, image.width, top + image.width * 9 // 16)).resize((1024, 576), Image.LANCZOS).save(OUT / f"{name}.tif", compression="tiff_lzw")
            if version == "1A1":
                save(image, f"game-{kind}", 1040, 656)


def sand():
    outside("Fennek_1A1_sand", f"{HILL} 240", "-4.8 1.7 7.3 0 1.5 0.2 35")
    save(shot("sand"), "10_sand", y=0.45)


def terrain():
    outside("Fennek_1A2", "3000 1600 180", FRONT)
    save(shot("terrain"), "game-terrain", 1040, 656, 0.4)


def smoke():
    outside("Fennek_1A1", f"{FIELD} 160", "-13 5 -19 2 2.5 12 45")
    t("crew", "2", 3)
    t("gun", "select 0", 1.5)
    for _ in range(3):
        t("gun", "fire 1", 0.7)
        t("gun", "fire 0", 0.5)
    time.sleep(4)
    save(shot("smoke"), "06_smoke", y=0.55)
    time.sleep(4)
    save(shot("smoke2"), "game-smoke", 1040, 656, 0.55)


def console():
    put("Fennek_1A2", f"{FIELD} 200")
    t("crew", "1", 5)
    t("cam", "0 1.6 -0.35 -0.42 1.05 0.5 60", 3)
    save(shot("console"), "08_console", y=0.15)


def master():
    t("gm", "Fennek", 3)
    window().save(OUT / "game-master_window.png")      # cut the bar out by hand


def driver():
    sit(f"{FIELD} 60", 0)
    save(shot("driver"), "07_driver", y=0.75)
    t("drive", "1 0 0 0")
    t("speed", "-9", 0.9)      # the screen needs real speed backwards
    t("speed", "-9", 0.5)
    save(shot("reverse"), "game-driver", 1040, 656, 0.8)
    t("drive", "1 0 0 1")


def sensor():
    sit(f"{FIELD} 40", 1)
    t("other", f"{TARGET} 0 72", 1.5)
    first, second = [[float(x) for x in v.split(",")] for v in re.findall(r"<([^>]*)>", t("other"))[:2]]
    slope = float(re.search(r"angles <([^>]*)>", t("report")).group(1).split(",")[1])
    up = math.degrees(math.atan2(second[1] - first[1] - 1.3, math.dist(first[::2], second[::2]))) - slope
    t("press", "TurretADSHold 1", 1)
    t("gun", f"aim 0 {up:.2f}", 2.5)
    for name, hour, sight in (("sensor", 14, 0), ("night", 20.4, 1)):      # later it is too dark for the night sight, earlier too bright
        t("time", str(hour))
        t("gun", f"sight {sight}", 2.5)
        t("gun", "laser", 0.8)
        image = window()
        image.save(RAW / f"{name}.png")
        scope = image.crop((781, 285, 2561, 2065))      # for a window of 3376 x 2580
        save(scope, f"game-{name}", 640, 640)
        if name == "sensor":
            wide = Image.new("RGB", (1920, 1080))
            wide.paste(scope.resize((1060, 1060), Image.LANCZOS), (430, 10))
            save(wide, "04_sensor_view")
    t("time", "14")
    t("gun", "sight 0")
    t("press", wait=1)
    t("seat", "turnout 1", 3.5)
    save(shot("hatch"), "game-hatch", 1040, 656, 0.9)


PICTURES = (nato, mast, cover, foliage, sand, terrain, smoke, console, master, driver, sensor)

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[2:] or [p.__name__ for p in PICTURES]
    if "no editor manager" in t("gm", "Nothing"):
        t("open", "worlds/GameMaster/GM_Arland.ent", 3)
        ps("size.ps1", 3000, 1800)
        t("play", "", 12)
        t("gm", "Nothing", 3)
    t("weather", "Clear")
    t("time", "14", 1)
    for picture in PICTURES:
        if picture.__name__ in wanted:
            picture()
            print(picture.__name__, flush=True)
