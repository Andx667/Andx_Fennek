"""Surface of the guns from the baked maps: phosphated steel rubbed bare at the edges, brass, sand-coloured paint, dirt only in recesses.
Usage: python make_gun_textures.py <output folder> [names, default M2 MG3 MG5 GMW; also BoSA]   reads export/gun_<name>.png, writes Fennek_Gun_<name>_BCR.tif and _NMO.tif"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); N = 2048
def noise(seed, *cells):
    r = np.random.default_rng(seed); t = np.zeros((N, N))
    for c, w in cells: t += w * np.asarray(Image.fromarray((r.random((c, c)) * 255).astype('uint8')).resize((N, N), Image.BICUBIC), float) / 255
    return t / sum(w for _, w in cells)
#        linear colour,          rough, metal, colour where worn,   rough, metal, wear
MAT = [((.0210, .0215, .0230), .50, .45, (.200, .197, .190), .33, .95, 1.0),      # phosphated steel
       ((.1500, .1480, .1430), .38, .95, (.330, .325, .315), .27, 1.0, .7),       # bright steel
       ((.0150, .0150, .0155), .74, .00, (.045, .045, .046), .58, .00, .7),       # plastic, rubber
       ((.0950, .0610, .0290), .70, .00, (.100, .092, .080), .45, .60, .75),      # sand paint
       ((.4100, .2500, .0800), .36, .95, (.600, .400, .160), .24, 1.0, .6),       # brass
       ((.3300, .1350, .0650), .38, .95, (.500, .240, .120), .28, 1.0, .6),       # copper
       ((.0600, .0720, .0260), .50, .00, (.120, .130, .070), .42, .00, .5),       # olive shell
       ((.0480, .0720, .0300), .62, .00, (.120, .120, .110), .45, .50, .7),       # cradle paint, only as a reserve
       ((.0060, .0080, .0110), .10, .00, (.010, .012, .015), .15, .00, .1)]       # lens
smooth = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
cloud, patch, grain, fine = noise(1, (9, 1), (24, .7), (60, .4)), noise(2, (90, 1), (240, .8), (500, .6)), noise(3, (1024, 1), (2048, .9)), noise(4, (700, 1), (2048, .6))
PAINT = {'BoSA': ((.0400, .0560, .0230), .58, .00, (.330, .325, .300), .38, .90, .85)}      # dark green on aluminium, chipped at the edges like in the photo
for g in sys.argv[2:] or ('M2', 'MG3', 'MG5', 'GMW'):
    MAT[7] = PAINT.get(g, MAT[7])
    im = Image.open(os.path.join(H, 'export', f'gun_{g}.png')).convert('RGB'); a = np.asarray(im, float) / 255
    dent = np.asarray(im.getchannel('R').filter(ImageFilter.GaussianBlur(2)), float) / 255; soft = np.asarray(im.getchannel('G').filter(ImageFilter.GaussianBlur(3)), float) / 255; edge = a[..., 1]; idx = np.clip(np.round(a[..., 2] * 10).astype(int) - 1, 0, len(MAT) - 1)
    T = [np.array([m[k] for m in MAT], float)[idx] for k in range(7)]; c, ro, me, c2, ro2, me2, amount = T
    worn = np.clip(smooth(edge, .10, .55) * smooth(patch, .30, .58) + smooth(soft, .10, .5) * smooth(patch, .55, .70) * .4, 0, 1) * amount * (1 - smooth(dent, .45, .8)); scratch = smooth(patch, .70, .76) * smooth(cloud, .5, .75) * .14 * amount; worn = np.maximum(worn, scratch)
    tone = (.80 + .40 * cloud + .22 * (grain - .5))[..., None]; col = c * tone * (1 - worn[..., None]) + c2 * worn[..., None]; rough = ro * (1 - worn) + ro2 * worn + .16 * (cloud - .5) + .10 * (grain - .5); metal = me * (1 - worn) + me2 * worn
    dirt = np.clip(smooth(dent, .30, .85) * (.35 + .6 * patch), 0, .6); col = col * (1 - dirt[..., None]) + np.array([.040, .034, .025]) * dirt[..., None]; rough = rough * (1 - dirt) + .88 * dirt; metal = metal * (1 - dirt * .8)
    srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055); bcr = np.dstack([srgb, np.clip(rough, .12, 1)])
    hgt = fine * .9 - worn * .25; dy, dx = np.gradient(hgt); k = np.where(idx == 4, .25, np.where(idx == 5, .25, 1.0)) * .55; nx, ny = -dx * k, -dy * k; ln = np.sqrt(nx * nx + ny * ny + 1); nmo = np.dstack([.5 + .5 * nx / ln, .5 + .5 * ny / ln, np.clip(metal, 0, 1), 1 - .75 * dent])
    for d, f in ((bcr, 'BCR'), (nmo, 'NMO')): Image.fromarray((d * 255).round().clip(0, 255).astype('uint8'), 'RGBA').save(os.path.join(OUT, f'Fennek_Gun_{g}_{f}.tif'), compression='tiff_lzw')
    print('GUN TEXTURE', g, 'worn %.3f dirt %.3f' % (worn.mean(), dirt.mean()))
