"""Mesh of the window covers: tiling plain weave, 16 threads on 32 mm, alpha = coverage. Run: python make_mesh_texture.py export/Textures"""
import sys
import numpy as np
from PIL import Image
N, T = 512, 16
OUT = sys.argv[1] if len(sys.argv) > 1 else 'export/Textures'
y, x = np.mgrid[0:N, 0:N] / N * T
fx, fy = np.abs(x % 1 - .5) * 2, np.abs(y % 1 - .5) * 2      # 0 in the middle of a thread
W = .58                                                       # half of the thread width
cov = np.maximum(np.clip((W - fx) * 9 + .5, 0, 1), np.clip((W - fy) * 9 + .5, 0, 1))
over = ((x.astype(int) + y.astype(int)) % 2).astype(float); lit = .75 + .25 * np.where(over > 0, 1 - fx ** 2, 1 - fy ** 2)
col = np.dstack([c * lit for c in (50, 51, 54)]); alpha = 255 * cov
Image.fromarray(np.dstack([col, alpha]).clip(0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/Fennek_Window_Mesh_BCA.tif', compression='tiff_lzw')
print('mesh coverage', round(float(cov.mean()), 2))
