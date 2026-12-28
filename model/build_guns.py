"""The guns as models of the game, one at a time, without the vehicle: skeleton, detail levels, colliders, place on their own sheet, .fbx and entry in export/manifest.json.
blender -b --factory-startup -P build_guns.py -- M2|MG3|MG5|GMW      then: blender -b export/gun_<gun>.blend -P bake_guns.py -- <gun>, make_gun_textures.py
Bones: w_root stays with the station, w_gun slides in the cradle and carries cover, handle, bolt and barrel; the rounds w_belt_00... hang on w_root. Andx_FennekGunComponent moves them."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); G = sys.argv[-1]; HERE = H
_s = open(os.path.join(H, 'build_fennek_detail.py'), encoding='utf-8').read(); exec(compile(_s.split('# ---- hull ----')[0], 'detail', 'exec')); exec('\n'.join(_s[_s.index('def prof('):].split('\n', 2)[:2])); HERE = H
import bmesh
for o in list(bpy.data.objects):
    if o is not root: bpy.data.objects.remove(o)
tx, ty, GZ, y0 = 0, -.28, .08, 0; GUNSET = (G,); STATION = 'FLW'      # origin = weapon mount
exec(compile(open(os.path.join(H, 'fennek_guns.py'), encoding='utf-8').read(), 'fennek_guns.py', 'exec'))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); O = bpy.data.objects; NAME = 'Fennek_' + G
def bone(n):
    n = n[len(G) + 1:]; m = re.match(r'(?:Round|Link)_(\d+)', n)
    if m: return 'w_belt_' + m[1]
    m = re.match(r'(Cover|Handle|Bolt|Barrel)', n); return 'w_' + m[1].lower() if m else 'w_root' if n.startswith('Cradle') else 'w_gun'
SRC = []                                                   # (name, bone, mesh)
for o in [o for o in O if o.type == 'MESH' and o.name.startswith(G + '_')]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); SRC.append((o.name, bone(o.name), me))
for o in list(O): bpy.data.objects.remove(o)
# one place on the sheet for all rounds: only the first one is unwrapped, the others are copies with the same corners
first = lambda n: not re.match(G + r'_(Round|Link)_(?!00)', n)
bpy.ops.object.select_all(action='DESELECT'); U = {}
for n, b, me in SRC:
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap')
    if first(n): o = O.new('u_' + n, me); col.objects.link(o); o.select_set(True); U[n] = o; bpy.context.view_layer.objects.active = o
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0015); bpy.ops.object.mode_set(mode='OBJECT')
for n, b, me in SRC:
    if first(n): continue
    a = O['u_' + re.sub(r'_(Round|Link)_\d\d', r'_\1_00', n)].data; q = [0.] * (len(a.loops) * 2); a.uv_layers[0].data.foreach_get('uv', q); assert len(a.loops) == len(me.loops), n; me.uv_layers[0].data.foreach_set('uv', q)
a2 = u2 = 0
for o in U.values():
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers[0].data
    for t in me.loop_triangles: p, q, r = (uv[i].uv for i in t.loops); u2 += abs((q - p).cross(r - p)) / 2; a2 += t.area
print('SHEET', G, 'pixels per metre at 2048: %d' % (2048 * math.sqrt(u2 / a2)))
for o in U.values(): bpy.data.objects.remove(o)
# ---- skeleton
C = bpy.data.collections.new(NAME); sc.collection.children.link(C); arm = O.new('Armature', bpy.data.armatures.new(NAME + '_Skeleton')); C.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
bore = Vector((0, FEED[G], BORE[G])); path = belt_path(G, 'FLW'); B = [('w_root', None, (0, 0, 0)), ('w_gun', 'w_root', tuple(bore))] + [('w_' + k, 'w_gun', tuple(bore + Vector(v))) for k, v in HINGE[G].items()] + [('w_belt_%02d' % i, 'w_root', (lambda q: (q[0], FEED[G], q[1]))(along(path, FIRST[G] + PITCH[G] * i))) for i in range(ROUNDS[G])]
for n, p, at in B: e = arm.data.edit_bones.new(n); e.head = at; e.tail = Vector(at) + Vector((0, .1, 0)); e.roll = 0; e.parent = arm.data.edit_bones.get(p) if p else None
bpy.ops.object.mode_set(mode='OBJECT'); assert {b for _, b, _ in SRC} <= {b[0] for b in B}, {b for _, b, _ in SRC} - {b[0] for b in B}
# ---- detail levels
GM_ = bpy.data.materials.new('Gun_' + G); man = {'meshes': {}, 'colliders': {}, 'materials': ['Gun_' + G], 'points': {}, 'bones': {}}
def level(k):
    bpy.ops.object.select_all(action='DESELECT'); new = []
    for n, b, me in SRC:
        v = [x.co for x in me.vertices]; d = math.dist([min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)])
        if d < (0, .012, .05, .12)[k] or (k == 3 and '_belt_' in b) or (k == 2 and '_Link_' in n): continue
        me = me.copy(); o = O.new('t', me); C.objects.link(o); o.vertex_groups.new(name=b).add(range(len(me.vertices)), 1, 'REPLACE'); o.select_set(True); new.append(o)
        r = ((1, .5, .2, .08), (1, .55, .22, 1))['_belt_' in b][k]
        if r < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = '%s_LOD%d' % (NAME, k); me = o.data
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_area() < 1e-8], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); return o
for k in range(4):
    o = level(k); me = o.data
    if k == 0:                                             # for the bake: with the original materials and only one round
        bake = O.new(G + '_Bake', me.copy()); sc.collection.objects.link(bake); gi = {g.index for g in o.vertex_groups if re.match(r'w_belt_(?!00)', g.name)}; bad = {v.index for v in me.vertices if v.groups[0].group in gi}
        b = bmesh.new(); b.from_mesh(bake.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in bad], context='VERTS'); b.to_mesh(bake.data); b.free(); bake['keep'] = 1
    me.materials.clear(); me.materials.append(GM_); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); m = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='wn')
    o.parent = arm; o.modifiers.new('Armature', 'ARMATURE').object = arm; v = [x.co for x in me.vertices]; man['meshes'][o.name] = {'tris': len(me.polygons), 'min': [round(min(p[i] for p in v), 3) for i in range(3)], 'max': [round(max(p[i] for p in v), 3) for i in range(3)]}
# ---- colliders and points
SHEET = 'metal_1mm_BF7032579F3C450F'; SM = bpy.data.materials.new(SHEET)
def link(o, b): m = o.matrix_world.copy(); C.objects.link(o); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = m
for n, part in (('Receiver', 'Receiver' if G != 'MG5' else 'BodyTan'), ('Barrel', 'Barrel')):
    b = bmesh.new(); [b.from_mesh(me) for q, _, me in SRC if q == G + '_' + part]; vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new(); [b.verts.new(v) for v in vs]; bmesh.ops.remove_doubles(b, verts=b.verts, dist=.012); r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('UCX_FG_' + n); b.to_mesh(me); b.free(); me.materials.append(SM); o = O.new('UCX_FG_' + n, me); link(o, 'w_root'); o['usage'] = 'FireGeo'; man['colliders'][o.name] = {'usage': 'FireGeo', 'materials': [SHEET]}
top = max(v.co.y for q, _, me in SRC if '_Barrel' in q or '_Receiver' in q for v in me.vertices)
e = O.new('socket_muzzle_weapon', None); e.empty_display_size = .1; e.matrix_world = Matrix.Translation((0, top + .004, BORE[G])) @ Matrix.Rotation(math.radians(-90), 4, 'X'); link(e, 'w_gun'); man['points'][e.name] = [0, round(top + .004, 4), BORE[G]]
for b in arm.data.bones: man['bones'][b.name] = {'pos': [round(v, 4) for v in b.head_local], 'parent': b.parent.name if b.parent else None, 'x': [1.0, 0.0, 0.0], 'y': [0.0, 1.0, 0.0], 'z': [0.0, 0.0, 1.0]}
man['belt'] = {'round': PITCH[G], 'first': FIRST[G], 'count': ROUNDS[G], 'y': FEED[G], **{s: [list(p) for p in belt_path(G, s)] for s in ('FLW', '1530')}}
OUT = os.path.join(H, 'export'); f = os.path.join(OUT, NAME + '.fbx'); bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=f, collection=C.name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))   # no user name in shared files
json.dump(man, open(os.path.join(OUT, 'manifest_%s.json' % G), 'w'), indent=1)      # added to manifest.json by build_guns.sh, four guns can be built side by side
for o in list(sc.collection.objects):
    if o.name != G + '_Bake': bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gun_%s.blend' % G)); print('GUN', G, {k: v['tris'] for k, v in man['meshes'].items()}, 'muzzle', round(top, 3), 'rear', man['meshes'][NAME + '_LOD0']['min'], man['meshes'][NAME + '_LOD0']['max'], len(B), 'bones')
