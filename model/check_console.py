"""Checks both consoles against everything else inside. Run: blender -b fennek_functional.blend -P check_console.py"""
import bpy
from mathutils.bvhtree import BVHTree
O = bpy.data.objects
def tree(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    V = [o.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F) if F else None
con = [o for o in O if o.type == 'MESH' and o.name.startswith(('Console_', 'CDet_', 'Screen_Weapon', 'Screen_BMS', 'Screen_Thermal'))]; names = {o.name for o in con}
rest = [o for o in list(bpy.data.collections['Interior'].objects) + [O[n] for n in ('Hull', 'Door_Leaf_L', 'Door_Leaf_R', 'Hatch_Ring_Left')] if o.type == 'MESH' and o.name not in names]
R = {o.name: tree(o) for o in rest}
hits = sorted({(o.name, n) for o in con for t in [tree(o)] if t for n, r in R.items() if r and t.overlap(r)}); print('CON hits', len(hits), hits)
for o in con:
    if o.name.startswith(('Console_Monitor', 'Console_Computer', 'Console_Stick_Base', 'Console_Keypad')) and 'Face' not in o.name: print('CON', o.name, [round(v, 2) for v in o.matrix_world.translation])
