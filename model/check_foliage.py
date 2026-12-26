"""Which camouflage branches reach into the cabin? A point is inside when a ray from it to the side meets the inner face of the wall first.
Run: blender -b fennek_functional.blend -P check_foliage.py [-- other_foliage.json]"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); O = bpy.data.objects

def wall():
    v, f = [], []
    for n in ('Hull', 'Door_Leaf_L', 'Door_Leaf_R'): k = len(v); v += [O[n].matrix_world @ x.co for x in O[n].data.vertices]; f += [tuple(i + k for i in p.vertices) for p in O[n].data.polygons]
    return BVHTree.FromPolygons(v, f)
def inside(W, box, margin=0):
    """deepest reach into the cabin in metres (0 = none)"""
    deep = 0
    for q in box[(np.abs(box[:, 0]) > .3) & (np.abs(box[:, 0]) < 1.27) & (box[:, 1] > -.80) & (box[:, 1] < 1.10) & (box[:, 2] > .42) & (box[:, 2] < 1.60)]:
        d = Vector((math.copysign(1, q[0]), 0, 0)); hit, n, _, t = W.ray_cast(Vector(q) - d * margin, d, .5)
        if hit and n.dot(d) < -.2: deep = max(deep, t)
    return deep

if __name__ == '__main__':
    sc = bpy.context.scene; sc.frame_set(1)
    src = open(os.path.join(H, 'place_foliage.py'), encoding='utf-8').read(); exec(src[src.index('C, G ='):src.index('P = list(PLANT)')])
    path = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(H, '..', 'Andx_Fennek', 'tools', 'foliage.json')
    W = wall(); S = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float); bad = 0
    BOX = np.array([(x, y, z) for x in np.linspace(-1, 1, 7) for y in np.linspace(-1, 1, 13) for z in np.linspace(-1, 1, 7)])
    for key, sprigs in json.load(open(path)).items():
        for i, (name, x, y, z, p, w, r, s) in enumerate(sprigs):
            a, b, c = (math.radians(q) for q in (-p, w, -r)); ca, sa, cb, sb, cc, sc_ = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
            K = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cc, -sc_, 0], [sc_, cc, 0], [0, 0, 1]])
            lo, hi = (np.array(q) for q in PLANT[name]); q = (np.array((x, y, z)) + ((lo + hi) / 2 * s + BOX * (hi - lo) / 2 * s) @ K.T) @ S
            if key.startswith('Door_'): q += np.array(O['Pivot_' + key[:6]].matrix_world.translation)
            t = inside(W, q)
            if t > .001: bad += 1; print('  INSIDE', key, i, name.split('/')[-1], '%.0f mm' % (t * 1000), 'at', q.mean(0).round(2))
    print('FOLIAGE CHECK', bad, 'branches reach into the cabin')
