"""Surfaces of the whole vehicle from the maps of bake_surface.py: worn paint, scuffed plastic, rubber, cloth, dirt in recesses, rounded edges.
Usage: python make_surface_textures.py <output folder> [Hull] [Ext] [Int]
<sheet>_BCR colour + roughness of the plain-colour parts, _NMO normals, metal, shading of everything, _MCR tint for painted parts (grey = no change),
_MASK red = bare metal (Int: also felt and lining), green = leather, blue = cloth (Int) or rubber (Ext), _VFX where dust and mud may lie."""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
OUT = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); N = 4096; T = 2048; F = 'float32'
P = json.load(open(os.path.join(H, 'palette.json'))); NAMES = list(P['swatches'])
fx = np.fft.fftfreq(T, 1 / T)[:, None]; fy = np.fft.rfftfreq(T, 1 / T)[None]; R = np.hypot(fx, fy)
def noise(seed, lo, hi, p=0.):
    s = np.fft.rfft2(np.random.default_rng(seed).standard_normal((T, T))); f = np.where(R > 0, R, 1)
    n = np.fft.irfft2(s * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (R > 0), s=(T, T)); return np.tile(((n - n.mean()) / n.std()).astype(F), (N // T, N // T))
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
cloud, blot, grit, fine = noise(1, 2, 14, 1.), noise(2, 12, 90, .8), noise(3, 90, 420, .4), noise(4, 200, 560, 0.)      # nothing finer than about four pixels, or the grain looks like single pixels
scr = np.zeros((T, T), 'uint8'); from PIL import ImageDraw                       # fine scratches in all directions
C = 4; im = Image.new('L', (T * C, T * C)); d = ImageDraw.Draw(im); g = np.random.default_rng(9)
for _ in range(1500):
    x, y = g.random(2) * T; a = g.normal(.5, .9); l = g.exponential(38) + 8; d.line((x * C, y * C, (x + np.cos(a) * l) * C, (y + np.sin(a) * l) * C), fill=int(g.integers(70, 255)), width=C)
scr = np.tile(np.asarray(im.resize((T, T), Image.BOX).filter(ImageFilter.GaussianBlur(.6)), F) / 255, (N // T, N // T))
#  kind: (worn colour, rough, metal, amount of wear, grain in the normals, dirt in recesses)
KIND = {'coat': ((.30, .30, .29), .42, .55, .95, .16, .75), 'plastic': ((.075, .077, .080), .55, 0, .55, .30, .55), 'rubber': ((.040, .040, .040), .85, 0, .5, .45, .8), 'metal': ((.40, .40, .39), .28, 1, .7, .12, .7),
        'cloth': ((.21, .205, .16), .95, 0, .30, .55, .55), 'leather': ((.045, .045, .046), .38, 0, .5, .25, .6), 'felt': ((.16, .16, .155), .96, 0, .04, .60, .55), 'wall': ((.52, .53, .50), .62, .1, .35, .16, .60), 'gloss': ((.5, .5, .5), .3, 0, 0, .0, .1)}
WHAT = {'Rubber_Black': 'rubber', 'Dark_Steel': 'coat', 'Steel': 'metal', 'Screen': 'gloss', 'Interior_Paint': 'wall', 'Seat_Fabric': 'cloth', 'Lamp': 'gloss', 'Lens_Glass': 'gloss', 'Light_Orange': 'gloss', 'Light_Red': 'gloss', 'Plate_White': 'plastic', 'Interior_Foam': 'felt', 'Interior_Liner': 'felt',
        'Interior_Dash': 'plastic', 'Seat_Leather': 'leather', 'Canvas': 'cloth', 'Interior_Green': 'coat', 'Hose_Blue': 'plastic', 'Mirror_Glass': 'gloss', 'Brass': 'metal', 'Dome_Sand': 'plastic', 'Lens_Violet': 'gloss', 'Strap_Web': 'cloth', 'Gun_Steel': 'metal', 'Lens_Coated': 'gloss', 'Cover_Vinyl': 'leather'}
COLOUR = {'Interior_Green': (.040, .054, .030), 'Interior_Paint': (.36, .385, .345), 'Interior_Liner': (.22, .225, .215), 'Hose_Blue': (.012, .045, .20), 'Rubber_Black': (.017, .017, .0175)}      # the plain swatches were too bright and pure
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
def put(name, *ch): Image.fromarray((np.dstack(ch) * 255).round().clip(0, 255).astype('uint8'), 'RGBA' if sum(c.shape[2] if c.ndim == 3 else 1 for c in ch) == 4 else 'RGB').save(os.path.join(OUT, 'Fennek_%s.tif' % name), compression='tiff_lzw')
for S in [a for a in sys.argv[2:]] or ['Hull', 'Ext', 'Int']:
    G = 4096 if S == 'Int' else 2048      # the cabin is seen from half a metre: masks and tint in full size, or chips and dirt have steps
    A, B, Q = (Image.open(os.path.join(H, 'export', 'surf_%s_%s.png' % (S, k))).convert('RGB') for k in 'ABN'); blur = lambda im, r: im.filter(ImageFilter.GaussianBlur(r)); ch = lambda im, i: np.asarray(im.getchannel(i), F) / 255
    As = blur(A, .8); dent, edge, wide = ch(As, 0), ch(As, 1), ch(blur(A, 2.5), 2); soft = ch(blur(A, 4), 1); ident = np.asarray(B.getchannel(0).filter(ImageFilter.ModeFilter(5)), F); ident = np.floor(ident / 255 * 50).astype(int); hgt, up = ch(B, 1) * 2.2, ch(B, 2) * 2 - 1
    paint = ident == 40; ident = np.where(ident < len(NAMES), ident, 0); inside = S == 'Int'
    tab = [[*COLOUR.get(n, P['swatches'][n][:3]), *P['swatches'][n][3:], *KIND[WHAT[n]][0], *KIND[WHAT[n]][1:]] for n in NAMES]; tab = np.array(tab, F); kind = np.array([WHAT[n] for n in NAMES]); K = lambda *n: np.isin(kind, n)[ident] & ~paint
    L = lambda i: tab[:, i][ident]
    amount = np.where(paint, .8, L(10)); recess = np.clip(dent * .8 + wide * .55, 0, 1)
    worn = np.clip(step(edge, .12, .55) * step(grit * .5 + blot * .7, -.35, 1.0) + step(soft, .10, .45) * step(blot, .6, 1.6) * .45, 0, 1) * (1 - step(dent, .5, .85)); worn = np.maximum(worn, scr * step(blot + cloud * .6, .2, 1.6) * .55 * (up > -.5)) * amount
    dirt = np.clip(step(recess, .18, .85) * (.55 + .22 * blot), 0, .85) * np.where(paint, .8, L(12))
    low = step(-hgt, -.75, -.38) if inside else step(-hgt, -1.05, -.35); lie = step(up, .55, .95) * (.45 + .30 * cloud + .18 * blot)          # dust: on what faces up, and low down
    dust = np.clip((low * (.42 + .2 * blot) + lie * (.30 if inside else .38)) * (1 - .5 * edge), 0, .75)
    tone = 1 + .085 * cloud + .05 * blot + .035 * grit
    col = np.dstack([L(0), L(1), L(2)]) * tone[..., None]; rough = L(3) + .05 * cloud + .05 * blot + .03 * grit; metal = L(4)
    w = worn[..., None]; col = col * (1 - w) + np.dstack([L(5), L(6), L(7)]) * w; rough = rough * (1 - worn) + L(8) * worn; metal = metal * (1 - worn) + L(9) * worn
    e = (soft * .20 * (1 - worn))[..., None]; col = col * (1 + e)                                                 # edges bleach before they chip
    d = dirt[..., None]; col = col * (1 - d) + np.array([.026, .022, .016], F) * d; rough = rough * (1 - dirt) + .90 * dirt; metal = metal * (1 - dirt)
    u = (dust * np.where(K('gloss'), .15, np.where(K('felt', 'wall'), .55, .8)))[..., None] * (.55 if inside else .7); col = col * (1 - u) + np.array([.155, .130, .095], F) * u; rough = rough * (1 - u[..., 0]) + .93 * u[..., 0]; metal = metal * (1 - u[..., 0])
    col = col * (1 - .35 * wide[..., None])
    if S != 'Hull': put(S + '_BCR', srgb(col), np.clip(rough, .05, 1))
    # normals (the game reads green downwards): rounded edges from the bake, grain by kind of surface, chips are dents
    q = np.asarray(Q, F) / 255 * 2 - 1; g_ = np.where(paint, .16, L(11)); h = fine * .5 * g_ + grit * .35 * g_ - worn * .55; h = h.astype(F); dy, dx = np.gradient(h); nz = np.maximum(q[..., 2], .25); nx, ny = q[..., 0] / nz - dx * .5, q[..., 1] / nz + dy * .5; ln = np.sqrt(nx * nx + ny * ny + 1)
    empty = np.asarray(B.convert('L'), F) == 0; nx[empty] = ny[empty] = 0; occl = np.clip(1 - .55 * dent - .75 * wide, .12, 1)
    put(S + '_NMO', nx / ln * .5 + .5, -ny / ln * .5 + .5, np.where(paint, 0, np.clip(metal, 0, 1)), occl)
    flat = np.ones((N, N), F)      # only for plain-colour parts, the hull has none on its sheet
    if S != 'Hull': put(S + '_Metal_NMO', flat * .5, flat * .5, np.where(paint, 0, np.clip(metal, 0, 1)), flat); f_ = os.path.join(OUT, 'Fennek_%s_Metal_NMO.tif' % S); Image.open(f_).resize((1024, 1024), Image.BOX).save(f_, compression='tiff_lzw')      # layer 1 only needs the metal, the rest is global
    # painted parts: tint around the middle grey
    m = np.ones((N, N, 3), F) * .5; m += (.010 * cloud + .008 * blot + .006 * grit)[..., None]; m += (soft * .055)[..., None]; k = (dirt * .55)[..., None]; m = m * (1 - k) + np.array([.27, .26, .245], F) * k; k = (dust * .55)[..., None]; m = m * (1 - k) + np.array([.565, .55, .525], F) * k      # the game multiplies strongly: small steps
    Image.fromarray((np.dstack([m, np.clip(.5 + .22 * dust + .12 * dirt - .10 * worn, 0, 1)]) * 255).round().clip(0, 255).astype('uint8'), 'RGBA').resize((G, G), Image.BOX).save(os.path.join(OUT, 'Fennek_%s_MCR.tif' % S), compression='tiff_lzw')
    bare = np.where(paint, step(worn, .30, .62), K('felt') * 1. if inside else 0); third = K('cloth') if inside else K('rubber')
    Image.fromarray((np.dstack([bare, K('leather') * 1., third * 1.]) * 255).round().astype('uint8'), 'RGB').resize((G, G), Image.BOX).save(os.path.join(OUT, 'Fennek_%s_MASK.tif' % S), compression='tiff_lzw')
    v = np.clip(.10 + 1.1 * dust + .6 * recess, 0, 1) * np.where(K('gloss'), .1, 1); md = np.clip(low * (.55 + .3 * blot) + .35 * recess * low, 0, 1) * np.where(K('gloss'), 0, 1)
    Image.fromarray((np.dstack([md, v, v, v]) * 255).round().clip(0, 255).astype('uint8'), 'RGBA').resize((G, G), Image.BOX).save(os.path.join(OUT, 'Fennek_%s_VFX.tif' % S), compression='tiff_lzw')
    print('SURFACE', S, 'worn %.3f dirt %.3f dust %.3f paint %.2f' % (worn.mean(), dirt.mean(), dust.mean(), paint.mean()))
