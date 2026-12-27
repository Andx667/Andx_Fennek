"""Export the live glass of the mirrors: one thin pane each, 1 mm in front of the modelled glass and centred on it. Andx_FennekMirrorsComponent hangs them on the folding mirrors for the driver.
A render target fills every surface with its material on an entity, so each mirror needs a model of its own.
Run: blender -b --factory-startup fennek_functional.blend -P mirror_panes.py      after write_manifest.py, independent of the baking"""
import bpy, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'export'); GAP = .001
O = bpy.data.objects; os.makedirs(OUT, exist_ok=True); MIRROR = bpy.data.materials.new('Mirror'); MAN = {}
PANES = {f'{n}_{s}': (f'Mirror_Glass_{n}_{s}', (0, -1, 0)) for n in ('Main', 'Low') for s in 'LR'}
for name, (glass, face) in PANES.items():
    o = O[glass]; m = o.matrix_world; p = max(o.data.polygons, key=lambda p: (m.to_3x3() @ p.normal).normalized().dot(Vector(face)) * p.area); face = (m.to_3x3() @ p.normal).normalized()
    co = [m @ o.data.vertices[i].co for i in p.vertices]; mid = sum(co, Vector()) / len(co); at = mid + face * GAP
    right, up = Vector((-face.y, face.x, 0)).normalized(), Vector((0, 0, 1))      # as the driver sees the glass
    w, h = (max(abs((c - mid).dot(a)) for c in co) for a in (right, up)); corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata([right * w * x + up * h * y for x, y in corners], [], [(0, 1, 2, 3)]); me.materials.append(MIRROR); uv = me.uv_layers.new(name='UVMap').data
    for i, (x, y) in enumerate(corners): uv[i].uv = ((1 - x) / 2, (y + 1) / 2)      # left and right swapped, as in a mirror
    me.update()
    if me.polygons[0].normal.dot(face) < 0: me.flip_normals()
    n = f'Fennek_Mirror_{name}'; c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); c.objects.link(O.new(n + '_LOD0', me)); f = os.path.join(OUT, n + '.fbx')
    bpy.ops.export_scene.fbx(filepath=f, collection=n, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
    u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))      # no user name in shared files
    MAN[n] = {'meshes': {n + '_LOD0': {'tris': 2}}, 'colliders': {}, 'materials': ['Mirror'], 'points': {}, 'bones': {}, 'centre': [round(v, 4) for v in at], 'face': [round(v, 4) for v in face], 'size': [round(2 * w, 4), round(2 * h, 4)]}
    print('PANE', n, MAN[n]['centre'], MAN[n]['size'])
F = os.path.join(OUT, 'manifest.json'); d = json.load(open(F)); d.update(MAN); json.dump(d, open(F, 'w'), indent=1)
