"""Tiling paint schemes, a shared normal map and number plates (.tif). Needs numpy and Pillow.
Usage: python make_textures.py <output folder> [plate text]   (the six digits are separate surfaces, see make_sign_textures.py)
_BCR = base colour + roughness in alpha, _NMO = normal X/Y (DirectX: green points down), metalness, ambient occlusion. The paint sheet covers 7.75 m."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; TEXT = sys.argv[2] if len(sys.argv) > 2 else 'Y-'; N = 2048
os.makedirs(OUT, exist_ok=True)
fx = np.fft.fftfreq(N, 1 / N)[:, None]; fy = np.fft.rfftfreq(N, 1 / N)[None]; F = np.hypot(fx, fy)
def noise(seed, lo, hi, p=0.):
    """seamless noise with lo..hi waves per tile, mean 0, deviation 1"""
    s = np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N))); f = np.where(F > 0, F, 1)
    n = np.fft.irfft2(s * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (F > 0), s=(N, N)); return (n - n.mean()) / n.std()
step = lambda x, w: np.clip(x / w + .5, 0, 1)
wob = noise(5, 20, 90, 1.) * .035                          # slightly uneven spray edge
def patch(seed, share):
    n = noise(seed, 1.5, 5.5) + wob; return step(n - np.quantile(n, 1 - share), .035)
dirt = noise(11, 2, 60, 1.2); fine = noise(12, 60, 500, .5)
def save(name, rgb, rough): Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(rough, 0, 1) * 255]).round().astype('uint8'), 'RGBA').save(os.path.join(OUT, name), compression='tiff_lzw')
C = lambda *c: np.array(c, float)[None, None]
# paint sheet: traced pattern, plain areas, dust towards the ground. Layout and shapes: camo_pattern.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import camo_pattern as CP
from PIL import ImageFilter
SZ = 4096; PM = SZ / CP.SHEET
def tiled(n, k=1): t = np.tile(n, (2 * k, 2 * k))[::k, ::k] if k > 1 else np.tile(n, (2, 2)); return t[:SZ, :SZ]
dirt4, fine4, wob4 = tiled(dirt), tiled(fine), tiled(noise(5, 12, 70, 1.))
def shapes(colour, view=CP.VIEW, soft=.045, lid=True):
    """soft mask of one colour over the whole sheet"""
    im = Image.new('L', (SZ, SZ)); d = ImageDraw.Draw(im)
    for v, polys in view.items():
        ox, oy, w, h = CP.AREA[v]; a0, b0 = {'L': (CP.Y0, CP.Z0), 'R': (CP.Y0, CP.Z0), 'T': (CP.Y0, CP.X0)}.get(v, (CP.X0, CP.Z0)); t = Image.new('L', (int(w * PM) + 1, int(h * PM) + 1)); q = ImageDraw.Draw(t)
        for c, p in polys: q.polygon([((x - a0) * PM, t.height - (y - b0) * PM) for x, y in p], fill=255 if c == colour else 0)
        im.paste(t, (int(ox * PM), SZ - int(oy * PM) - t.height))
    if colour == 'B' and lid: ox, oy, w, h = CP.AREA['K']; d.rectangle((ox * PM, SZ - (oy + h) * PM, (ox + w) * PM, SZ - oy * PM), fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(soft * PM)), 'float32') / 255
    return np.clip((m - .5 + wob4 * .035) / .16 + .5, 0, 1)
black4 = shapes('B'); brown4 = shapes('N') * (1 - black4)
dust = np.zeros((SZ, SZ), 'float32')
for v in 'LRFA':                                           # road dust: strongest low on the sides
    ox, oy, w, h = CP.AREA[v]; y0, y1 = SZ - int((oy + h) * PM), SZ - int(oy * PM); z = CP.ZT - (np.arange(y1 - y0) / PM); dust[y0:y1, int(ox * PM):int((ox + w) * PM)] = (np.clip((1.05 - z) / .75, 0, 1) ** 1.5)[:, None]
dust = np.clip(dust * (.62 + .30 * dirt4 + .14 * wob4), 0, 1) * .62
# wear maps from bake_wear.py: recesses, edges
cav, edge = np.zeros((SZ, SZ), 'float32'), np.zeros((SZ, SZ), 'float32')
for v in 'LRTFA':
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export', 'wear_%s.png' % v)
    if not os.path.isfile(f): sys.exit('Missing %s: run bake_wear.py first' % f)
    ox, oy, w, h = CP.AREA[v]; x0, y0, x1, y1 = int(ox * PM), SZ - int((oy + h) * PM), int((ox + w) * PM), SZ - int(oy * PM)
    im = Image.open(f).convert('RGB'); wide = np.asarray(im.filter(ImageFilter.GaussianBlur(9)).resize((x1 - x0, y1 - y0), Image.BICUBIC), 'float32')[..., 1] / 255      # large tilted faces are no edges
    q = np.asarray(Image.open(f).convert('RGB').filter(ImageFilter.GaussianBlur(.7)).resize((x1 - x0, y1 - y0), Image.BICUBIC), 'float32') / 255
    cav[y0:y1, x0:x1] = q[..., 0]; edge[y0:y1, x0:x1] = np.clip((q[..., 1] - wide * 1.05) * 1.5, 0, 1)
blot4, grit4 = tiled(noise(71, 3, 26, 1.1)), tiled(noise(72, 70, 420, .6))
def smear(n, k):                                            # rain streaks: noise pulled downwards
    c = np.cumsum(np.concatenate([n[-k:], n]), 0, dtype='float64'); r = (c[k:] - c[:-k]) / k; return ((r - r.mean()) / r.std()).astype('float32')
streak4 = smear(tiled(noise(73, 30, 300, .4)), 330)
side = np.zeros((SZ, SZ), 'float32')
for v in 'LRFA': ox, oy, w, h = CP.AREA[v]; side[SZ - int((oy + h) * PM):SZ - int(oy * PM), int(ox * PM):int((ox + w) * PM)] = 1
grime = np.clip(step(cav - .30 + .06 * blot4, .55) * .62 + side * step(streak4 - 1.3, 1.6) * step(blot4 - .1, 2.2) * .22 + (1 - side) * step(blot4 - .8, 1.8) * .16, 0, .8)
chips = step(edge * .55 + .13 * grit4 + .10 * blot4 - .52, .10) * step(edge - .16, .12)          # bare spots, only on edges
settle = np.clip((1 - side) * step(blot4 + .35 * dirt4 - .1, 2.6) * .26 + side * step(-streak4 - 1.0, 1.8) * step(-blot4, 2.2) * .10, 0, 1)
def paint(name, base, *layers, wear=1., size=2048):
    a = np.broadcast_to(C(*base), (SZ, SZ, 3)).astype('float32').copy()
    for m, c in layers: a += (C(*c) - a) * m[..., None]
    a *= (1 + .050 * dirt4 + .012 * fine4 + .035 * blot4)[..., None]                                # sun-bleached and darker areas
    a += (C(122, 109, 88) - a) * (np.clip(dust + settle, 0, .85) * wear)[..., None]
    a += (C(31, 28, 23) - a) * (grime * (.45 + .55 * wear))[..., None]
    a += (a * .45 + C(78, 76, 70) - a) * (chips * .75 * (.5 + .5 * wear))[..., None]
    rough = np.clip(.70 + .035 * dirt4 + .02 * fine4 + .25 * dust + .12 * grime - .10 * chips, 0, 1)
    im = Image.fromarray(np.dstack([np.clip(a, 0, 255), rough * 255]).round().astype('uint8'), 'RGBA')
    if size != SZ: im = im.resize((size, size), Image.BOX)
    im.save(os.path.join(OUT, 'Fennek_Paint_%s_BCR.tif' % name), compression='tiff_lzw')
paint('Flecktarn', (66, 72, 56), (brown4, (86, 69, 58)), (black4, (43, 43, 42)), size=SZ)
paint('Green', (66, 72, 56))
brown_s = shapes('N', CP.VIEW_TROPENTARN); olive_s = shapes('O', CP.VIEW_TROPENTARN) * (1 - brown_s)
paint('Tropentarn', (158, 139, 107), (olive_s, (101, 100, 74)), (brown_s, (109, 91, 69)), wear=.7, size=SZ)      # RAL 1039, 6040 and 8031 with a film of dust: the photos show little contrast
# winter: washable white, brushed by hand over the three colours. Parts of the dark patches stay bare, the pattern shines through thin spots, edges are rubbed off, rain washes it down
def soft(m, r): return np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r * PM)), 'float32') / 255
brush4 = smear(tiled(noise(74, 40, 260, .5)), 60); body4 = shapes('B', lid=False); near = soft(body4, .13)
# bare strips along the borders of the black patches, broken up by noise: black on one side, green or brown on the other
bare = step(.27 - np.abs(near - .42) + .17 * tiled(noise(8, 2, 7)) - .10 + .05 * blot4 + .012 * grit4 + .018 * brush4, .13)
thin = np.clip(.05 + .13 * step(blot4 - .3, 2.) + .10 * step(streak4 - 1.2, 1.6) * side * step(blot4 + .2, 2.), .02, .4)
rub = step(edge * .7 + .16 * grit4 + .14 * blot4 - .42, .22) * step(edge - .10, .12)
white = (1 - bare) * (1 - thin) * (1 - .85 * rub)
ox, oy, w, h = CP.AREA['P']; q = np.arange(SZ) / PM; u, v = np.abs(q - ox - w / 2)[None], np.abs(CP.SHEET - q - oy - h / 2)[:, None]
gear = ((u < .70) & (v < .92)).astype('float32')                                                 # weapon station, sensor: all white, as in the photo
arch = ((q > ox - .05)[None] & (CP.SHEET - q > oy - .05)[:, None]).astype('float32') * (1 - gear)   # inside of the wheel arches: nobody paints there
white = np.maximum(white * (1 - arch), gear * (1 - thin) * (1 - .5 * rub)); black_w = body4 * (1 - arch)
paint('Winter', (66, 72, 56), (brown4, (86, 69, 58)), (black_w, (43, 43, 42)), (white, (182, 185, 182)), wear=.6, size=SZ)
h = noise(31, 160, 900, .4) * .4; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .03; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .03; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
nmo = np.dstack([(-dx * z * .5 + .5), (-dy * z * .5 + .5), np.zeros((N, N)), np.ones((N, N))])
Image.fromarray((nmo * 255).round().astype('uint8'), 'RGBA').save(os.path.join(OUT, 'Fennek_Paint_NMO.tif'), compression='tiff_lzw')
# burnt metal for the wreck: soot, bare grey steel and rust
soot = step(noise(41, 1, 40, 1.1) - .1, 1.6)[..., None]; rust = step(noise(42, 2, 90, 1.) - .9, 1.0)[..., None]; a = C(72, 70, 68) * (1 + .05 * fine)[..., None]; a += (C(112, 66, 40) - a) * rust; a += (C(20, 19, 19) - a) * soot * .9
save('Fennek_Wreck_BCR.tif', a, .93 - .1 * rust[..., 0])
# number plate 520 x 110 mm: black border, German flag, black characters
W, H = 2080, 440; im = Image.new('RGB', (W, H), (232, 232, 226)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, W - 11, H - 11), 40, outline=(18, 18, 18), width=16)
for i, c in enumerate(((20, 20, 20), (190, 20, 25), (235, 185, 20))): d.rectangle((62, 150 + i * 47, 212, 150 + i * 47 + 46), fill=c)
f = ImageFont.truetype('bahnschrift.ttf', 340); x0, y0, x1, y1 = d.textbbox((0, 0), TEXT, font=f); t = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(t).text((-x0, -y0), TEXT, font=f, fill=255)
w = min(330, int(t.width * 300 / t.height)); t = t.resize((w, 300)); im.paste((18, 18, 18), (238, 70), t)
im = im.resize((1024, 256), Image.LANCZOS); im.putalpha(140); im.save(os.path.join(OUT, 'Fennek_Plate_BCR.tif'), compression='tiff_lzw')
# weight of the dust and mud layers in the game's vehicle material: everywhere the same
Image.new('RGBA', (16, 16), (255, 255, 255, 255)).save(os.path.join(OUT, 'Fennek_VFX.tif'), compression='tiff_lzw')
