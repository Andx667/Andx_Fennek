"""Lists interior assemblies that cut into each other or into the hull. Run: blender -b fennek_functional.blend -P check_clipping.py"""
import bpy, re
from mathutils.bvhtree import BVHTree
from collections import defaultdict
O = bpy.data.objects; bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
def group(n):
    for k in ('CDet', 'Foot_Net', 'Headset_Tray', 'Headset_Rear', 'Visor_', 'Loom', 'Overhead_Plug', 'Overhead_Lead', 'Seat_Driver', 'Seat_Left', 'Seat_Right', 'Console', 'Screen_Weapon', 'Screen_BMS', 'Screen_Thermal', 'Dash', 'Screen_Rear', 'Selector', 'Steering', 'Pedal', 'Radio', 'Overhead_Box_0', 'Overhead_Box_1'):
        if n.startswith(k): return {'CDet': 'Console', 'Screen_Weapon': 'Console', 'Screen_BMS': 'Console', 'Screen_Thermal': 'Console', 'Screen_Rear': 'Dash'}.get(k, k)
    return re.sub(r'(_\d+)+$', '', n)
G = {}
for o in list(bpy.data.collections['Interior'].objects) + [O['Hull'], O['Door_Leaf_L'], O['Door_Leaf_R']]:
    if o.type != 'MESH': continue
    me = o.evaluated_get(dg).to_mesh(); V = [o.matrix_world @ v.co for v in me.vertices]
    if V: G[o.name] = (BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons]), V, [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)])
def inside(t, V):
    d = 0
    for v in V:
        c, n, i, q = t.find_nearest(v)
        if c is not None and (v - c).dot(n) < 0: d = max(d, q)
    return d
hits = defaultdict(list); N = sorted(G)
for i, a in enumerate(N):
    for b in N[i + 1:]:
        if group(a) == group(b): continue
        A, B = G[a], G[b]
        if any(A[3][k] < B[2][k] or B[3][k] < A[2][k] for k in range(3)) or not A[0].overlap(B[0]): continue
        d = max(inside(A[0], B[1]), inside(B[0], A[1])) if 'Hull' not in (a, b) else inside(G['Hull'][0], G[a if b == 'Hull' else b][1])
        hits[tuple(sorted((group(a), group(b))))].append((round(d * 1000), a, b))
for k, v in sorted(hits.items(), key=lambda x: -max(x[1])[0]): print('CLIP %4d mm  %s / %s   (%s, %s)  %d pairs' % (max(v)[0], *k, *max(v)[1:], len(v)))
