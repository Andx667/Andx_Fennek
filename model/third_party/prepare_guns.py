"""Turns the downloaded guns into clean parts: welded, straight, true to scale, thinned out, named by what they do. Only needed again to change something about that.
Usage: blender -b --factory-startup -P prepare_guns.py -- MG3|MG5|M2|GMW <downloaded .glb>   -> <gun>_<author>/<gun>_parts.glb
Result: bore = y axis, muzzle at +y, belt from the left (-x), y = 0 is the middle of a round in the feed. <part>.<n>: the name before the dot decides bone and material (fennek_guns.py)."""
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector
G, SRC = sys.argv[sys.argv.index('--') + 1:][:2]; HERE = os.path.dirname(os.path.abspath(__file__))
DIR = {'MG3': 'mg3_kingstonlee96', 'MG5': 'mg5_DU1701', 'M2': 'm2_haoliu95', 'GMW': 'gmg_ScurvyWoof'}[G]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); bpy.ops.import_scene.gltf(filepath=SRC); bpy.context.view_layer.update()
RZ = lambda d: Matrix.Rotation(math.radians(d), 4, 'Z'); T = lambda *v: Matrix.Translation(v); S = lambda f: Matrix.Scale(f, 4)
# the round in the feed: MG3 cartridge middle at y -.076, MG5 feed at x -.053, M2 rounds at x -.4575, GMW mouth at y -.090
TO = {'MG3': T(0, .076, 0), 'MG5': S(.96) @ T(0, .053, -.0355) @ RZ(90), 'M2': S(1.47) @ T(0, 0, 0) @ RZ(-90 + 6.52) @ T(.4575, -.0165, -1.503), 'GMW': T(0, -.090, 0) @ RZ(180) @ T(-.0015, 0, -.3965)}[G]
P = []      # (source object name, material, mesh)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me = o.data.copy(); me.transform(TO @ o.matrix_world); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=3e-5); b.verts.ensure_lookup_table()
    seen = set()
    for v0 in b.verts:                                     # loose pieces
        if v0.index in seen: continue
        q = [v0]; seen.add(v0.index); vs = []
        while q:
            v = q.pop(); vs.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen: seen.add(w.index); q.append(w)
        ix = {v: i for i, v in enumerate(vs)}; fs = {f for v in vs for f in v.link_faces}
        if not fs: continue
        m = bpy.data.meshes.new('p'); m.from_pydata([v.co[:] for v in vs], [], [[ix[v] for v in f.verts] for f in fs]); P.append((((o.parent.name if o.parent else '') + '|' + o.name), o.data.materials[0].name if o.data.materials else '', m))
    b.free()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def box(me): return [(min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices)) for i in range(3)]
def like(b, lo, hi, tol=.004): return all(abs(b[i][0] - lo[i]) < tol and abs(b[i][1] - hi[i]) < tol for i in range(3))
OUT = []; put = lambda n, me: OUT.append((n, me))
def bounds(points):      # bounds given in the coordinates of the download
    q = [TO @ Vector((x, y, z)) for x in points[0] for y in points[1] for z in points[2]]; return [min(p[i] for p in q) for i in range(3)], [max(p[i] for p in q) for i in range(3)]

if G == 'MG5':
    for src, mat, me in P:
        b = box(me); part = src.split('|')[0]; tan = mat.startswith('v-172') or mat.startswith('h-267')
        if any(k in part for k in ('stock', 'bipod', 'trigga', 'safety', 'handguard', 'front iron', 'rear iron', 'empty ammo', '76251 case', '76251 empty', '76251_0')): continue
        if '100rnd ammo box' in part: continue
        if part.startswith('76251 belt'): put('Link' if mat.startswith('h-190') else 'RoundTip' if mat.startswith('copper') else 'Round', me); continue
        if part.startswith('mg5 receiver') and b[2][0] < -.12: continue                    # grip
        if b[2][1] < -.050 and len(me.polygons) < 60: continue                             # its screws
        n = 'Cover' if 'cover_17' in part else 'Bolt' if 'bolt carrier' in part else 'Handle' if 'charging' in part else 'Barrel' if 'flash hider' in part or (mat.startswith('h-190') and '21in' in part and b[1][1] > .55) else 'Body'
        put(n + ('Tan' if tan else ''), me)
elif G == 'GMW':
    for src, mat, me in P:
        b = box(me); n = src.split('|')[1].split('.')[0]; cx = (b[0][0] + b[0][1]) / 2; big = len(me.polygons)
        if b[2][0] < -.115 or n in ('Object_5', 'Object_6') or big < 6: continue                   # tripod, box, its rounds
        if n == 'Object_11' and b[0][0] < -.06 and b[2][0] < .04: continue                         # parts of the box
        if n in ('Object_10', 'Object_4', 'Object_7') or (n == 'Object_8' and abs(cx + .034) < .003 and b[0][1] - b[0][0] < .002): continue      # lettering
        if b[0][1] - b[0][0] < .30 and (abs(cx) > .07 or (b[1][0] < -.33 and b[2][1] > .07)): continue      # spade grips, rod of the sight
        if b[1][0] < -.40 and b[2][1] < 0: continue                                                # brackets of the grips
        put('Barrel' if b[1][1] > .5 else 'Body', me)
elif G == 'M2':
    for src, mat, me in P:
        b = box(me); d = Vector([q[1] - q[0] for q in b]).length
        if mat.startswith('turret_mount') or mat.startswith('crate'): continue
        if mat.startswith('bullet'):
            put('Link' if 'link' in mat else 'Round', me); continue
        lo, hi = bounds(((-.304, -.287), (.031, .078), (1.528, 1.543)))
        handle = all(b[i][0] > lo[i] - .012 and b[i][1] < hi[i] + .012 for i in range(3)) or like(b, *bounds(((-.315, -.282), (.025, .033), (1.482, 1.543))), .02)
        if mat.startswith('m2hb_grips') and not handle: continue
        if not handle and b[1][1] < -.485: continue                                                # spade grips and their frame, behind the back plate
        put('HandleGrip' if handle and mat.startswith('m2hb_grips') else 'Handle' if handle else 'Barrel' if b[1][1] > .6 or like(b, *bounds(((-.748, -.703), (.029, .066), (1.486, 1.520))), .012) else 'Body', me)
else:
    for src, mat, me in P:
        me['src'] = src
        b = box(me); y0, y1 = b[1][0] - .076, b[1][1] - .076; x0, x1 = b[0]; z0, z1 = b[2]; k = len(me.polygons)
        if k == 796: put('Round', me); continue
        if k == 422: put('Link', me); continue
        if k == 136 and x1 < -.2: continue
        is_ = lambda lo, hi: all(abs(v - w) < .004 for v, w in zip((x0, y0, z0, x1, y1, z1), lo + hi))
        if is_((-.03, -.585, -.089), (.029, -.391, .05)) or z0 < -.1 or (z1 < -.018 and (x0 < -.04 or y0 > -.05)): continue      # stock, grip, bracket, cradle
        if x1 < -.095 or z0 < -.075 or is_((-.002, -.18, -.073), (.001, -.16, -.048)): continue
        if is_((-.243, -.114, -.102), (-.098, -.039, -.011)) or is_((-.245, -.115, -.01), (-.096, -.038, .028)): continue
        n = 'Barrel' if is_((-.017, -.018, -.017), (.018, .545, .019)) else 'Bolt' if is_((.007, -.118, .018), (.022, -.065, .033)) else 'Handle' if is_((.032, -.221, -.059), (.077, -.127, .031)) or is_((.03, -.243, -.03), (.065, -.182, -.008)) else 'Cover' if is_((-.045, -.348, .014), (.032, -.027, .05)) or (z0 >= .026 and -.352 < y0 and y1 < -.015 and x1 - x0 < .09) else 'Body'
        put(n, me)

# one round and one link are enough, the belt is made of copies
for n in ('Round', 'RoundTip', 'Link'):
    q = [me for k, me in OUT if k == n]
    if len(q) > 1: keep = sorted(q, key=lambda me: (len(me.polygons), -box(me)[0][1]))[len(q) // 2]; OUT = [(k, me) for k, me in OUT if k != n or me is keep]
r = [me for k, me in OUT if k == 'Round']
if r:
    c = box(r[0]); m = T(*(-(q[0] + q[1]) / 2 for q in c))
    if G == 'MG5': m = Matrix.Rotation(math.radians(-90), 4, 'X') @ RZ(-90) @ m           # stands upright in the download
    print('ROUND', [round(q[1] - q[0], 4) for q in c], 'middle', [round((q[0] + q[1]) / 2, 4) for q in c])
    for k, me in OUT:
        if k in ('Round', 'RoundTip', 'Link'): me.transform(m)
# thin out what is far too fine; planes stay, edges stay
LIMIT = {'M2': lambda d: 24 + 3300 * d, 'MG3': lambda d: 1e9, 'MG5': lambda d: 1e9, 'GMW': lambda d: 1e9}[G]; total = 0; cnt = {}
for n, me in OUT:
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); b = box(me); d = math.dist([q[0] for q in b], [q[1] for q in b]); t = sum(len(p.vertices) - 2 for p in me.polygons)
    lim = {'Round': 230, 'RoundTip': 60, 'Link': 150}.get(n, LIMIT(d))
    if t > lim:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = lim / t; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    o.data.name = o.name; o.data.materials.clear(); t = sum(len(p.vertices) - 2 for p in o.data.polygons); cnt[n] = cnt.get(n, 0) + t; total += t
os.makedirs(os.path.join(HERE, DIR), exist_ok=True); f = os.path.join(HERE, DIR, G.lower() + '_parts.glb')
bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_materials='NONE', export_texcoords=False, export_normals=False)
A = [box(o.data) for o in bpy.data.objects]; print('PARTS', G, total, cnt, os.path.getsize(f), 'all', [(round(min(a[i][0] for a in A), 3), round(max(a[i][1] for a in A), 3)) for i in range(3)])
