"""One swatch per plain-colour material (.tif), from palette.json written by export_fennek.py. Usage: python make_palette_texture.py <output folder>"""
import sys, os, json
import numpy as np
from PIL import Image
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'palette.json'))); NC, NR = P['grid']; S = 128
a = np.zeros((NR * S, NC * S, 4)); n = np.zeros_like(a); n[..., :2] = .5; n[..., 3] = 1; a[..., 3] = .8
for k, (r, g, b, ro, me) in enumerate(P['swatches'].values()):
    c = np.array([r, g, b]); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); s = np.s_[k // NC * S:(k // NC + 1) * S, k % NC * S:(k % NC + 1) * S]; a[s] = [*c, ro]; n[s] = [.5, .5, me, 1]
for d, f in ((a, 'BCR'), (n, 'NMO')): Image.fromarray((d * 255).round().clip(0, 255).astype('uint8'), 'RGBA').save(os.path.join(sys.argv[1], f'Fennek_Parts_{f}.tif'), compression='tiff_lzw')
