"""Sight reticle of the weapon station: neutral cross with a mil scale. 80 mil over the whole picture at 4x."""
from pathlib import Path
from PIL import Image, ImageDraw
N, SS, MIL = 1024, 4, 80
S = N * SS
p = S / MIL
c = S / 2
lines = []
for a in (-1, 1):
    lines += [((c + a * 2 * p, c), (c + a * 30 * p, c))]                       # horizontal arms, open centre
lines += [((c, c + 2 * p), (c, c + 30 * p)), ((c, c - 2 * p), (c, c - 8 * p))]
for m in range(5, 31, 5):
    h = 1.2 if m % 10 else 2.2
    for a in (-1, 1):
        lines += [((c + a * m * p, c - h * p / 2), (c + a * m * p, c + h * p / 2))]
    lines += [((c - h * p / 2, c + m * p), (c + h * p / 2, c + m * p))]
img = {}
for w in (0.42, 0.18):
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    for (x0, y0), (x1, y1) in lines:
        e = w * p / 2
        d.rectangle((min(x0, x1) - e, min(y0, y1) - e, max(x0, x1) + e, max(y0, y1) + e), fill=255)
    r = (0.28 if w < 0.3 else 0.42) * p                                        # aiming dot
    d.ellipse((c - r, c - r, c + r, c + r), fill=255)
    img[w] = m.resize((N, N), Image.LANCZOS)
rgb = Image.composite(Image.new("RGB", (N, N), (150, 255, 130)), Image.new("RGB", (N, N), (8, 14, 8)), img[0.18])
rgb.putalpha(img[0.42].point(lambda v: int(v * 0.9)))
out = Path(__file__).parent / "export" / "Textures" / "Fennek_Reticle_UI.tif"
rgb.save(out, compression="tiff_lzw")
print(out)

# palette of the thermal camera: coldest left, hottest right (white = hot), never quite black or white like a real display
ramp = Image.new("RGB", (256, 16))
for x in range(256):
    v = round(10 + 240 * x / 255)
    ramp.paste((v, v, v), (x, 0, x + 1, 16))
ramp.save(out.with_name("Fennek_Thermal_UI.tif"), compression="tiff_lzw")

# Lines over the picture of the JFST's reversing camera: the width of the vehicle on flat ground, marks 3, 5 and 10 m behind the lens.
# Camera as in tools/build_addon.py: 1.61 m high, 20 degrees down, field of view 48 degrees, square picture.
import math
H, OFF, DOWN, HALF, WIDE = 1.61, 0.03, math.radians(20), math.tan(math.radians(24)), 1.275
W, SW = 512, 2048


def ground(side, dist):
    depth = dist * math.cos(DOWN) + H * math.sin(DOWN)
    return tuple(SW / 2 * (1 + v / depth / HALF) for v in (side - OFF, H * math.cos(DOWN) - dist * math.sin(DOWN)))


marks = [(ground(s * WIDE, 1.2), ground(s * WIDE, 10)) for s in (-1, 1)] + [(ground(s * WIDE, d), ground(s * WIDE * 0.72, d)) for s in (-1, 1) for d in (3, 5, 10)]
layers = []
for w in (30, 14):
    m = Image.new("L", (SW, SW), 0)
    for a, b in marks:
        ImageDraw.Draw(m).line((a, b), fill=255, width=w)
    layers.append(m.resize((W, W), Image.LANCZOS))
over = Image.composite(Image.new("RGB", (W, W), (150, 255, 130)), Image.new("RGB", (W, W), (8, 14, 8)), layers[1])
over.putalpha(layers[0])
over.save(out.with_name("Fennek_Width_UI.tif"), compression="tiff_lzw")
