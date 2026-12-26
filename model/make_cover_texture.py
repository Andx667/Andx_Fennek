"""Cut-fabric texture for the fitted camouflage cover (.tif, one tile covers 2 m). Needs numpy, Pillow. Usage: python make_cover_texture.py <output folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; N = 2048; rng = np.random.default_rng(12)
f = np.hypot(np.fft.fftfreq(N, 1 / N)[:, None], np.fft.rfftfreq(N, 1 / N)[None]); q = np.where(f > 0, f, 1)
def nz(s, lo, hi, p=0.): n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(s).standard_normal((N, N))) * np.exp(-(q / hi) ** 4) * (f >= lo) * q ** -p, s=(N, N)); return (n - n.mean()) / n.std()
hole, lip, shade = (Image.new('L', (N, N)) for _ in range(3)); D = [ImageDraw.Draw(i) for i in (hole, lip, shade)]
def crescent(d, x, y, r, a, w, v):
    """half-moon cut, drawn on all wrapped copies"""
    A = np.linspace(-1.9, 1.9, 22); o = [(r * math.cos(t), r * math.sin(t)) for t in A]; i = [((r - w * math.cos(t / 1.9 * math.pi / 2)) * math.cos(t), (r - w * math.cos(t / 1.9 * math.pi / 2)) * math.sin(t)) for t in A[::-1]]; c, s = math.cos(a), math.sin(a)
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if -80 < x + ox < N + 80 and -80 < y + oy < N + 80: d.polygon([(x + ox + u * c - v_ * s, y + oy + u * s + v_ * c) for u, v_ in o + i], fill=v)
n = 26; g = N / n
for i in range(n):
    for j in range(n):
        x, y = (i + .5 * (j % 2) + rng.uniform(-.2, .2)) * g, (j + rng.uniform(-.2, .2)) * g; r = rng.uniform(22, 31); a = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2]) + rng.uniform(-.5, .5)
        crescent(D[2], x + 5, y + 8, r + 9, a, 24, 255); crescent(D[1], x, y, r - 8, a, 9, 255); crescent(D[0], x, y, r, a, 11, 255)
B = lambda im, s: np.asarray(im.filter(ImageFilter.GaussianBlur(s)), float) / 255
ho, li, sh = B(hole, 1.2), B(lip, 2), B(shade, 7); step = lambda x, w: np.clip(x / w + .5, 0, 1)
a = nz(3, 1, 4) + .04 * nz(4, 10, 60, 1); b = nz(9, 1, 4) + .04 * nz(5, 10, 60, 1); br = step(a - np.quantile(a, .72), .02)[..., None]; bl = step(b - np.quantile(b, .83), .02)[..., None]
C = lambda *c: np.array(c, float)[None, None]; weave = nz(8, 300, 900); alpha = 255 * (1 - np.clip(ho * 1.6 - .55, 0, 1) * (nz(7, 2, 12) > .2))
# woodland; desert; snow (white with grey, after the photo of a Fennek in Lithuania): base, two patch colours, how dark the cuts are
for name, base, c1, c2, cut in (('', (70, 84, 60), (112, 88, 70), (44, 46, 46), .75), ('Tropentarn_', (152, 133, 103), (118, 98, 75), (112, 108, 82), .70), ('Winter_', (170, 173, 171), (159, 162, 158), (147, 150, 149), .82)):
    col = C(*base) * (1 + .05 * nz(6, 2, 30, 1))[..., None]; col += (C(*c1) - col) * br; col += (C(*c2) - col) * bl
    col *= (1 - .30 * sh + .30 * li * (.3 if name == 'Winter_' else 1) + .05 * weave)[..., None]; col *= (1 - cut * ho)[..., None]
    Image.fromarray(np.dstack([col.clip(0, 255), alpha]).astype('uint8'), 'RGBA').save(f'{OUT}/Fennek_Cover_{name}BCA.tif', compression='tiff_lzw')
h = 1.0 * li - 1.4 * ho - .3 * sh + .03 * weave; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.6; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.6; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
Image.fromarray((np.dstack([-dx * z * .5 + .5, -dy * z * .5 + .5, np.zeros((N, N)), 1 - .5 * sh]) * 255).clip(0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/Fennek_Cover_NMO.tif', compression='tiff_lzw')
