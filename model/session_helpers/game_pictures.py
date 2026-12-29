"""In-game pictures for the guide and the Workshop page, all on Arland in clear weather.

  python game_pictures.py OUT_FOLDER [name ...]     without names: all of them

Start the Workbench freshly first (tools/workbench.py start); set REFORGER_TOOLS and REFORGER_GAME if it is not in the
default Steam folder. Opening the world a second time in the same session crashes the Workbench, so the script only opens it
if no game is running. Needs Pillow and pwsh.
"""
import math
import re
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import workbench as wb

OUT = Path(sys.argv[1]).resolve()
ONLY = {x[1:] for x in sys.argv[2:] if x[0] == "="}      # "=name": only this picture of guide, variants or extras
RAW = OUT / "raw"
FIELD, HILL = "2960 1640", "2950 1560"
LAKE, ROAD = "1878.7 1511.7 207", "1704.3 3145.8 142"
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
    w = min(image.width, image.height * 2639 // 2119)      # the angle counts for the height: the same section whatever shape the window has
    image = image.crop(((image.width - w) // 2, 0, (image.width - w) // 2 + w, image.height))
    image.save(RAW / f"{name}.png")
    file.unlink()
    return image


def window():
    """The whole World Editor window: the reticle and the menus are only visible here"""
    for old in RAW.glob("win*.png"):
        old.unlink()
    ps("win.ps1", RAW / "win")
    return max((Image.open(f).convert("RGB") for f in RAW.glob("win*.png")), key=lambda i: i.width)


def display(name):
    """The screen of a sight, for a window of 3376 x 2580"""
    image = window()
    image.save(RAW / f"{name}.png")
    screen = image.crop((352, 116, 2991, 2235))      # the whole game picture
    for strip in ((0, 0, 2639, 34), (0, 0, 6, 2119)):      # frame rate and version of the test build, edge of the window
        screen.paste((0, 0, 0), strip)
    return screen


def save(image, name, w=1920, h=1080, y=0.5):
    k = min(image.width / w, image.height / h)
    a, b = int(w * k), int(h * k)
    x0, y0 = (image.width - a) // 2, int((image.height - b) * y)
    image.crop((x0, y0, x0 + a, y0 + b)).resize((w, h), Image.LANCZOS).save(OUT / f"{name}.jpg", quality=88, optimize=True, progressive=True)


def put(variant, place, camera=FRONT):
    """The world only moves near the camera and only while the Game Master is open or the player has a soldier"""
    prefab = f"Prefabs/Vehicles/Wheeled/Fennek/{variant}.et"
    guid = re.search(r"\{[0-9A-F]{16}\}", (ROOT / f"{prefab}.meta").read_text()).group(0)
    t("cam", camera)
    t("spawn", f"{guid}{prefab} {place}", 0.3)
    t("user", "-60 0 -60")      # no soldier in the picture
    t("cam", camera, 1)
    t("drive", "1 0 0 1", 2)      # wakes the physics, otherwise the vehicle hovers


def control():
    """The player takes over the test soldier. Do not call "me" again: that opens the Game Master once more"""
    t("me", "", 2)
    for _ in range(8):
        if "opened false" in t("gm", "close", 2):
            return
    sys.exit("the Game Master does not close")


def sit(place, seat):
    """The player sits in a 1A2"""
    put("Fennek_1A2", place)
    t("crew", str(seat), 3)
    control()


def outside(variant, place, camera, wait=0.0):
    put(variant, place, camera)
    if wait:
        t("signal", "Fennek_Mast_Lift 1", wait)
    t("cam", camera, 1.5)


def act(name, wait=1.0):
    """Performs the first action whose line contains the name"""
    found = [x for x in t("actions").splitlines() if name in x and "allowed true" in x]
    print("  ", name, t("act", found[0].split()[0]) if found else "not found", flush=True)
    time.sleep(wait)


def lens(position, target, mm):
    """Camera of the Blender pictures (x right, y forward, z up, focal length) -> game (x right, y up, z forward, vertical angle)"""
    (x, y, z), (a, b, c) = position, target
    return f"{x} {z} {y} {a} {c} {b} {2 * math.degrees(math.atan(18 / mm * 2119 / 2639)):.1f}"


HERO = "-5.2 1.75 7.4 -0.1 1.15 0.1 30"
WEAPON = lens((-1.7, 3.9, 2.85), (.45, .75, 2.18), 62)
# picture of the guide: variant, camera, signals, seconds to wait for them
GUIDE = {
    "mast": ("Fennek_1A1", lens((-7.6, 4.6, 1.9), (-.35, -.35, 1.75), 42), "Fennek_Mast_Lift 1", 7),
    "hatches": ("Fennek_1A1", lens((-3.9, 5.7, 4.0), (-.10, .75, 1.35), 40), "Fennek_Hatch_Driver 1 Fennek_Hatch_Left 1 Fennek_Hatch_Gunner 1", 2.5),
    "doors": ("Fennek_1A1", lens((-4.4, -2.9, 1.75), (-.8, .75, 1.0), 40), "", 0),
    "reel": ("Fennek_1A1", lens((-2.0, -4.7, 1.5), (-.72, -2.4, .72), 45), "Fennek_Reel_Flap 1", 2.5),
    "sign": ("Fennek_1A1", lens((-1.35, 5.1, 1.35), (-.22, 2.75, .93), 60), "", 0),
    "weapon-gmw": ("Fennek_1A1", lens((-1.5, 3.2, 2.65), (.36, .45, 2.0), 66), "", 0),
    "weapon-mg3": ("Fennek_1A1_MG3", lens((-1.5, 3.2, 2.65), (.36, .45, 2.0), 66), "", 0),
    "weapon-m2": ("Fennek_1A2", WEAPON, "", 0),
    "weapon-mg5": ("Fennek_1A2_MG5", WEAPON, "", 0),
    "a2-front": ("Fennek_1A2", lens((-4.6, 8.2, 1.9), (-.05, .35, 1.25), 46), "", 0),
    "a2-rear": ("Fennek_1A2", lens((3.9, -7.4, 2.5), (.05, -.5, 1.25), 44), "", 0),
    "jfst": ("Fennek_JFST", lens((-6.6, 7.2, 1.9), (-.2, .1, 1.75), 40), "Fennek_Mast_Lift 1", 7),
    "jfst-rear": ("Fennek_JFST", lens((2.6, -7.0, 2.2), (0, -1.0, 1.45), 42), "", 0),
    "pionier-roof": ("Fennek_Pionier", lens((-3.9, -4.3, 3.7), (-.45, -.9, 1.7), 44), "", 0),
}


def guide():
    for name, (variant, camera, signals, wait) in GUIDE.items():
        if ONLY and name not in ONLY:
            continue
        rear = float(camera.split()[2]) < 0
        t("time", "9.5" if name == "doors" or not rear else "17")      # the sun behind the camera
        put(variant, LAKE, camera)
        if signals:
            t("signal", signals, wait)
        if name == "doors":      # the signal belongs to the server's door state
            t("user", "-1.9 0 0.6", 1.5)
            act("OpenVehicleDoor", 2.5)
            t("user", "-60 0 -60")
        t("cam", camera, 1.5)
        image = shot(name)
        save(image, name, 1400, 875)
        if name == "weapon-m2":
            save(image, "05_weapon_station_m2")
        print("  ", name, flush=True)


def variants():
    """Every variant from the same place: guide pictures and the Game Master previews (.tif)"""
    t("time", "9.5")
    guide_names = {"1A1": "paint-flecktarn", "1A1_green": "paint-green", "1A1_tropentarn": "paint-tropentarn", "1A1_winter": "paint-winter", "1A1_cover": "cover", "Pionier_1A2": "pionier-1a2"}
    for meta in sorted((ROOT / "Prefabs/Vehicles/Wheeled/Fennek").glob("Fennek_*.et.meta")):
        name = meta.name[:-8]
        short = name[7:]
        if short == "Base" or ONLY and name not in ONLY:
            continue
        outside(name, LAKE, HERO)
        image = shot(name)
        save(image, short + "_preview", 1024, 576)
        k = min(image.width / 4, image.height / 3)      # the menu draws them 4:3
        x, y = int((image.width - 4 * k) / 2), int((image.height - 3 * k) / 2)
        image.crop((x, y, x + int(4 * k), y + int(3 * k))).resize((800, 600), Image.LANCZOS).save(OUT / f"{name}.tif", compression="tiff_lzw")
        (OUT / (short + "_preview.jpg")).unlink()
        image = Image.open(RAW / f"{name}.png")
        if short in guide_names:
            save(image, guide_names[short], 1400, 875)
        if short in ("1A1_leaves", "1A1_conifer"):
            save(image, "game-" + short[4:], 1040, 656)
        if short == "1A1":
            save(image, "hero", 1800, 1012)
            save(image, "01_flecktarn")
            save(image, "preview")
        print("  ", name, flush=True)


def thumbnail():
    """Square picture for the project list of the Workbench launcher: belongs next to addon.gproj"""
    t("time", "9.5")
    outside("Fennek_1A1", LAKE, "-5.2 1.75 7.4 -0.1 1.15 0.1 38")
    image = shot("thumbnail")
    k = min(image.size)
    x, y = (image.width - k) // 2, (image.height - k) // 2
    image.crop((x, y, x + k, y + k)).resize((512, 512), Image.LANCZOS).save(OUT / "thumbnail.png", optimize=True)


def extras():
    """Window covers, winch, tripod, ground sensor: set up by a soldier as in the game"""
    if not ONLY or "window-covers" in ONLY:
        t("time", "9.5")
        put("Fennek_1A2", LAKE, HERO)
        t("user", "-1.6 0 0.3", 0.5)
        act("Attach window covers", 2)
        t("user", "-60 0 -60")
        t("cam", "-3.9 1.9 6.1 -0.1 1.25 0.8 34", 2)
        save(shot("window-covers"), "window-covers", 1600, 900)
    if not ONLY or "tripod" in ONLY:
        t("time", "12")
        camera = lens((-2.3, -13.0, 1.9), (-2.0, -3.6, .95), 45)
        put("Fennek_1A1", f"{FIELD} 0", camera)      # the soldier looks north and sets it up in front
        t("user", "-1.6 0 -3.2", 0.5)
        act("ReelFlapAction", 3)
        act("Set up sensor", 3)
        t("user", "-1.6 0 -4.5", 0.5)
        act("Carry tripod", 1)
        t("user", "-3.6 0 -6.9", 1.5)
        act("Carry tripod", 1)      # "user" brings a new soldier, the one before has dropped it
        act("Put tripod down", 2)
        t("user", "-60 0 -60")
        t("cam", camera, 2)
        image = shot("tripod")
        save(image, "tripod", 1400, 875)
        save(image, "03_tripod")
    if not ONLY or "ground-sensor" in ONLY:
        t("time", "17")
        put("Fennek_1A1", ROAD, "2.4 0.9 -6.4 4.0 0.35 -7.55 45")
        t("user", "1.0 0 -3.6", 1)
        act("GroundSensorStoreAction", 1.5)
        t("user", "4 0 -8", 1)
        act("GroundSensorAction", 2)
        t("user", "-60 0 -60")
        t("cam", "5.3 1.0 -10.6 3.6 0.42 -7.4 36", 2)
        save(shot("ground-sensor"), "ground-sensor", 1400, 875)


def winch():
    """The hook hangs on a second vehicle; soldiers of the test tool look north, so everything stands in that direction"""
    t("time", "9.5")
    camera = lens((-2.3, 7.3, 1.45), (.25, 3.3, .78), 48)
    put("Fennek_1A1", f"{FIELD} 0", camera)
    t("other", f"{TARGET} 0.7 11.5", 2)
    t("user", "0.3 0 3.9", 1)
    act("Take winch hook", 1)
    t("user", "0.7 0 8.0", 1)
    act("Take hook", 1)      # "user" brings a new soldier, the one before has dropped it
    act("Attach hook", 1.5)
    t("user", "-60 0 -60")
    t("cam", camera, 2)
    save(shot("winch"), "winch", 1400, 875)


def mast():
    t("time", "14")
    outside("Fennek_1A1", f"{FIELD} 60", "5.2 2.4 -6.8 0 2.05 0 40", 7)
    save(shot("mast"), "02_mast", y=0.55)


def cover():
    t("time", "14")
    outside("Fennek_1A1_cover", f"{HILL} 200", FRONT)
    save(shot("cover"), "09_camouflage_cover", y=0.4)


def tropentarn():
    t("time", "14")
    outside("Fennek_1A1_tropentarn", f"{HILL} 240", "-4.8 1.7 7.3 0 1.5 0.2 35")
    save(shot("tropentarn"), "10_tropentarn", y=0.45)


def terrain():
    t("time", "14")
    outside("Fennek_1A2", "3000 1600 180", FRONT)
    save(shot("terrain"), "game-terrain", 1040, 656, 0.4)


def smoke():
    t("time", "14")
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
    """Views into the cabin"""
    t("time", "11")
    put("Fennek_1A2", f"{FIELD} 200", "0 1.6 -0.35 -0.42 1.05 0.5 60")
    for name, camera in {"driver": "0 1.47 0.74 0.03 1.13 1.7 74"}.items():
        t("cam", camera, 3)
        save(shot(name), name, 1199, 658)


def commander():
    """The screens are only live for a player on the seat"""
    t("time", "11")
    sit(f"{FIELD} 40", 2)
    t("gm", "Nothing", 3)      # its camera can be moved, the player's cannot
    t("cam", "0.25 1.5 0.05 0.42 1.2 0.6 82", 3)
    save(shot("console-gunner"), "console-gunner", 1199, 658)
    sit(f"{FIELD} 40", 1)
    act("BMSPowerUserAction", 5)
    t("gm", "Nothing", 3)
    for name, camera in {"console": "-0.36 1.5 0.02 -0.33 1.22 0.6 86", "console-map": "-0.12 1.46 0.05 0.02 1.32 0.6 70"}.items():
        t("cam", camera, 3)
        image = shot(name)
        save(image, name, 1199, 658)
        if name == "console-map":
            save(image, "08_console")


def master():
    t("gm", "Fennek", 3)
    t("cam", HERO, 1)
    window().save(OUT / "game-master_window.png")      # cut the bar out by hand; import new previews first


def driver():
    sit(f"{FIELD} 60", 0)
    save(shot("driver"), "07_driver", y=0.75)
    t("drive", "1 0 0 0")
    t("speed", "-9", 0.9)      # the screen needs real speed backwards
    t("speed", "-9", 0.5)
    save(shot("reverse"), "game-driver", 1040, 656, 0.8)
    t("drive", "1 0 0 1")
    put("Fennek_JFST", f"{FIELD} 60")      # thermal camera with the width of the vehicle
    t("other", f"{TARGET} 0 -9", 0.5)
    t("crew", "0", 3)
    control()
    t("drive", "1 0 0 0")
    t("speed", "-4", 0.9)
    t("speed", "-4", 0.4)
    shot("reverse-jfst").crop((1830, 1230, 2590, 1710)).resize((1040, 657), Image.LANCZOS).save(OUT / "game-reverse-jfst.jpg", quality=88)
    t("drive", "1 0 0 1")


def camouflage():
    """The action menu is only visible in the window"""
    t("time", "14")
    put("Fennek_1A1", f"{FIELD} 90")
    t("user", "2.0 0 -1.9", 1)
    control()
    window().save(OUT / "game-camouflage_window.png")      # cut out by hand


def elevation():
    """Angle from the vehicle to the middle of the target vehicle"""
    first, second = [[float(x) for x in v.split(",")] for v in re.findall(r"<([^>]*)>", t("other"))[:2]]
    slope = float(re.search(r"angles <([^>]*)>", t("report")).group(1).split(",")[1])
    return math.degrees(math.atan2(second[1] - first[1] - 1.3, math.dist(first[::2], second[::2]))) - slope


def sensor():
    sit(f"{FIELD} 40", 1)
    t("other", f"{TARGET} 0 72", 1.5)
    up = elevation()
    t("press", "TurretADSHold 1", 1)
    t("gun", f"aim 0 {up:.2f}", 2.5)
    for name, hour, sight in (("sensor", 14, 0), ("night", 20.4, 1), ("thermal", 2, 2)):      # the night sight is optional for players, but can always be set here; later it is too dark for the night sight, earlier too bright
        t("time", str(hour))
        t("gun", f"sight {sight}", 2.5)
        t("gun", "laser", 0.8)
        screen = display(name)
        save(screen, f"game-{name}", 1040, 835)
        if name == "sensor":
            wide = Image.new("RGB", (1920, 1080))
            wide.paste(screen.resize((1345, 1080), Image.LANCZOS), (287, 0))
            save(wide, "04_sensor_view")
    t("time", "14")
    t("gun", "sight 0")
    t("press", wait=1)
    t("seat", "turnout 1", 3.5)
    save(shot("hatch"), "game-hatch", 1040, 656, 0.9)


def gunsight():
    sit(f"{FIELD} 40", 2)
    t("other", f"{TARGET} 0 110", 1.5)
    t("press", "TurretADSHold 1", 1)
    t("gun", f"aim 0 {elevation():.2f}", 2.5)
    t("gun", "zoom 1", 1)
    t("gun", "laser", 2)      # the picture moves with the range, so aim again
    t("gun", f"aim 0 {elevation() + 0.35:.2f}", 2)
    save(display("gunsight"), "game-gunsight", 1040, 835)
    t("press", wait=1)


PICTURES = (guide, variants, thumbnail, extras, winch, mast, cover, tropentarn, terrain, console, commander, driver, sensor, gunsight, camouflage, smoke, master)

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    wanted = [x for x in sys.argv[2:] if x[0] != "="] or [p.__name__ for p in PICTURES]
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
