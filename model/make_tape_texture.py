"""Olive fabric tape over the number plate: three strips stuck on by hand, one over the other.
Usage: python make_tape_texture.py <output folder>   writes Fennek_Plate_Tape_BCR.tif and Fennek_Plate_Tape_NMO.tif"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]; W, H = 1024, 256; CM = W / 52; rng = np.random.default_rng(11)     # the plate is 52 x 11 cm


def noise(sx, sy):
    """Soft noise with blobs of sx x sy pixels, -1 to 1"""
    a = rng.random((max(2, int(H / sy) + 2), max(2, int(W / sx) + 2))) * 2 - 1
    return np.asarray(Image.fromarray(a.astype('f4'), 'F').resize((W, H), Image.BICUBIC))


y, x = np.mgrid[0:H, 0:W].astype('f4')
height = np.zeros((H, W), 'f4'); tone = np.zeros((H, W), 'f4'); shade = np.ones((H, W), 'f4')
for centre, slope, colour in ((44, -.012, -.05), (214, .010, .04), (128, .006, 0)):      # the middle strip comes last
    top = centre + (x - W / 2) * slope - 2.5 * 23.3 + noise(60, H)[0] * 1.2; bottom = top + 5 * 23.3
    on = np.clip(np.minimum(y - top, bottom - y) + .5, 0, 1)
    near = np.exp(-np.maximum(np.maximum(top - y, y - bottom), 0) / 3.5) * (1 - on)
    shade = np.where(on > .5, 1, shade * (1 - .45 * near)); tone = tone * (1 - on) + colour * on; height = height + on * 1.6
crease = np.zeros((H, W), 'f4')
for _ in range(16):      # creases and bubbles from sticking it on
    cx, cy, a, l = rng.uniform(0, W), rng.uniform(0, H), rng.normal(1.45, .35), rng.uniform(25, 90)
    u = (x - cx) * np.cos(a) + (y - cy) * np.sin(a); v = -(x - cx) * np.sin(a) + (y - cy) * np.cos(a) + 4 * np.sin(u / 23)
    crease += rng.uniform(.6, 1.5) * np.exp(-(v / 2.2) ** 2 - (u / l) ** 2)
crease += .9 * noise(45, 30)
weave = .10 * np.sin(x * 2 * np.pi / 5) + .07 * np.sin(y * 2 * np.pi / 5)
height = height + crease + weave
dirt = np.clip(noise(120, 60) * .5 + noise(22, 16) * .35, -1, 1)
k = (1 + tone + .05 * crease + .25 * weave + .10 * dirt) * shade
rgb = np.stack([k * c for c in (76, 80, 55)], -1); mud = np.clip((y / H - .72) * 1.6 + dirt * .3, 0, .4)[..., None]
rgb = rgb * (1 - mud) + np.array((92, 80, 60)) * mud
rough = np.clip(172 + 22 * dirt + 25 * mud[..., 0], 0, 255)
Image.fromarray(np.dstack([rgb, rough]).clip(0, 255).astype('u1'), 'RGBA').save(os.path.join(OUT, 'Fennek_Plate_Tape_BCR.tif'), compression='tiff_lzw')
gy, gx = np.gradient(height); n = np.stack([-gx * .55, gy * -.55, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)      # green points down
nmo = np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.zeros((H, W)), shade])
Image.fromarray((nmo * 255).round().clip(0, 255).astype('u1'), 'RGBA').save(os.path.join(OUT, 'Fennek_Plate_Tape_NMO.tif'), compression='tiff_lzw')
