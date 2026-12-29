"""Stage 4: gives every painted and plain-colour part of the exported models its own place on a sheet (second UV set) and bakes edges, recesses and rounded normals.
Three sheets: Hull (painted parts of the body), Ext (everything else outside: plain-colour parts, weapon stations, kits, wheels) and Int (everything lit by the cabin's probe). make_surface_textures.py turns the maps into textures.
Plain-colour parts use the sheet for their colour too (both UV sets), painted parts keep the camouflage sheet in the first set.
Run after export_fennek.py: blender -b export/fennek_export.blend -P bake_surface.py [-- nobake]   -> export/surf_*.png, export/fennek_surface.blend, new .fbx files"""
import bpy, bmesh, os, sys, re, math, json, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
OUT = os.path.dirname(bpy.data.filepath); SIZE = 4096; O = bpy.data.objects; sc = bpy.context.scene; t0 = time.time(); NOBAKE = 'nobake' in sys.argv
say = lambda *a: print('SURF %5.1f s' % (time.time() - t0), *a, flush=True)
SHEET = {'Hull': ('Paint_Hull',), 'Ext': ('Paint_Exterior', 'Vehicle_Parts', 'Vehicle_Parts_Clean'), 'Int': ('Vehicle_Parts_Int', 'Vehicle_Parts_Floor', 'Paint_Exterior_Int')}
PAINT = {'Paint_Hull', 'Paint_Exterior', 'Paint_Exterior_Int'}; MAT2SHEET = {m: s for s, ms in SHEET.items() for m in ms}
P = json.load(open(os.path.join(OUT, '..', 'palette.json'))); NC, NR = P['grid']; NAMES = list(P['swatches'])
DECAL = ('Sign_', 'Plate_Digit', 'Markings'); SKIP = ('Fennek_Wreck', 'Fennek_Light', 'Fennek_Cover', 'Fennek_BMS'); RX = re.compile(r'^(Fennek_\w+?)_LOD(\d)$')
LODS = {}
for o in O:
    m = RX.match(o.name)
    if o.type == 'MESH' and m and not o.name.startswith(SKIP) and any(x and x.name in MAT2SHEET for x in o.data.materials): LODS.setdefault(m[1], {})[int(m[2])] = o
BASE = {n: d[0] for n, d in LODS.items()}; say(len(BASE), 'models')
for o in bpy.context.view_layer.objects: o.hide_set(False); o.select_set(False)
for o in BASE.values(): o.data.uv_layers.active = o.data.uv_layers['UV_Metres']

def geometry(me):
    n = len(me.polygons); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); lv = np.empty(n * 3, 'i4'); me.loops.foreach_get('vertex_index', lv); no = np.empty(n * 3, 'f4'); me.polygons.foreach_get('normal', no); mi = np.empty(n, 'i4'); me.polygons.foreach_get('material_index', mi)
    return v.reshape(-1, 3), lv.reshape(-1, 3), no.reshape(-1, 3), np.array([MAT2SHEET.get(m.name if m else '', '') for m in me.materials])[mi], np.array([m.name if m else '' for m in me.materials])[mi]
def getuv(me, layer): a = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[layer].data.foreach_get('uv', a); return a.reshape(-1, 3, 2)
def setuv(me, layer, a): me.uv_layers[layer].data.foreach_set('uv', a.astype('f4').ravel())

# ---- number of the swatch, read before the first UV set is overwritten
for n, d in LODS.items():
    for o in d.values():
        me = o.data; uv = getuv(me, 'UVMap').mean(1); _, _, _, _, mn = geometry(me); ix = (np.floor((1 - uv[:, 1]) * NR) * NC + np.floor(uv[:, 0] * NC)).astype(int).clip(0, NC * NR - 1); ix = np.where(np.isin(mn, list(PAINT)), 40, ix)
        a = me.attributes.new('swatch', 'INT', 'FACE'); a.data.foreach_set('value', ix.astype('i4'))

# ---- unwrap: flat projections per part, all in the same scale; faces nobody can see get little room
rng = np.random.default_rng(1); D = rng.normal(size=(28, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
EYES = [Vector((x, y, z)) for x in (-.95, -.46, 0, .46, .95) for y in (-.7, -.2, .3, .9, 1.4) for z in (.62, 1.0, 1.42)]
def seen(name, me):
    v, lv, no, sh, mn = geometry(me); c = v[lv].mean(1); vis = np.ones(len(lv), bool)
    solid = [i for i in range(len(lv)) if mn[i] not in ('Glass', 'Lamp_Glass') and not mn[i].startswith(DECAL)]; tree = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(k) for k in lv[i]) for i in solid])
    for i in range(len(lv)):
        if not sh[i]: continue
        n = Vector(no[i]); p = Vector(c[i]) + n * .003
        if sh[i] == 'Int' and name == 'Fennek_Body':
            ok = False
            for e in EYES:
                d = e - p; l = d.length
                if d.dot(n) <= 0: continue
                if tree.ray_cast(p, d / l, l)[0] is None: ok = True; break
        else:
            ok = False
            for d in D:
                d = Vector(d); d = d if d.dot(n) > 0 else -d
                if tree.ray_cast(p, d, 4)[0] is None: ok = True; break
        vis[i] = ok
    return vis
def opened(o):
    """copy of the mesh with the cable reel flap open: closed, its inside and the reel would be baked black"""
    me = o.data.copy(); g = o.vertex_groups.get('v_reel_flap'); arm = o.find_armature()
    if not g or not arm: return me
    h = o.matrix_world.inverted() @ arm.matrix_world @ arm.data.bones['v_reel_flap'].head_local; M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(85), 4, 'X') @ Matrix.Translation(-h); k = 0
    for v in me.vertices:
        if any(q.group == g.index and q.weight > .5 for q in v.groups): v.co = M @ v.co; k += 1
    me.update(); say(o.name, 'flap points', k, 'hinge', [round(x, 2) for x in h]); return me
def bare(me):
    """without the see-through signs: they lie just above the paint and would leave a black box on it"""
    ix = {i for i, m in enumerate(me.materials) if m and m.name.startswith(DECAL)}; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in ix], context='FACES'); b.to_mesh(me); b.free(); return me
VIS = {n: seen(n, opened(o)) for n, o in BASE.items()}; say('visible', {n: round(float(v.mean()), 2) for n, v in VIS.items()})
def islands(lv, uv, sel):
    """number of the connected UV piece of every selected face"""
    par = {}
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    q = np.round(uv * 200000).astype('i8'); idx = np.nonzero(sel)[0]
    for i in idx:
        k = [(int(lv[i, j]), int(q[i, j, 0]), int(q[i, j, 1])) for j in range(3)]
        for a in k: par.setdefault(a, a)
        r = find(k[0])
        for a in k[1:]: par[find(a)] = r
    num = {}; out = np.full(len(lv), -1)
    for i in idx: out[i] = num.setdefault(find((int(lv[i, 0]), int(q[i, 0, 0]), int(q[i, 0, 1]))), len(num))
    return out, len(num)
BOOST = {'Fennek_Wheel': 1.2, 'Fennek_Window_Covers': .5}; ISL = {}; SOFT_SCALE = .6
SOFT = [NAMES.index(n) for n in ('Interior_Liner', 'Interior_Foam', 'Seat_Fabric', 'Seat_Leather', 'Canvas') if n in NAMES]      # their grain comes from the game's tiled textures: less room on the sheet, more for the rest
for s in SHEET:
    G = [(n, o) for n, o in BASE.items() if any(m and m.name in SHEET[s] for m in o.data.materials)]
    bpy.ops.object.select_all(action='DESELECT')
    for n, o in G:
        sh = geometry(o.data)[3]; o.data.polygons.foreach_set('select', sh == s); o.data.edges.foreach_set('select', np.zeros(len(o.data.edges), bool)); o.data.vertices.foreach_set('select', np.zeros(len(o.data.vertices), bool)); o.data.polygons.foreach_set('hide', sh != s); o.select_set(True)
    bpy.context.view_layer.objects.active = G[0][1]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); say(s, 'projected')
    for n, o in G:                                             # rescale every piece around its corner
        v, lv, no, sh, _ = geometry(o.data); uv = getuv(o.data, 'UV_Metres'); sel = sh == s; isl, cnt = islands(lv, uv, sel); f = isl >= 0
        ar = np.linalg.norm(np.cross(v[lv[:, 1]] - v[lv[:, 0]], v[lv[:, 2]] - v[lv[:, 0]]), axis=1) / 2; tot = np.bincount(isl[f], ar[f], cnt); vis = np.bincount(isl[f], (ar * VIS[n])[f], cnt) / np.maximum(tot, 1e-12)
        sw = np.empty(len(lv), 'i4'); o.data.attributes['swatch'].data.foreach_get('value', sw); mild = np.bincount(isl[f], (ar * np.isin(sw, SOFT))[f], cnt) / np.maximum(tot, 1e-12) > .5
        under = np.bincount(isl[f], (ar * ((no[:, 2] < -.7) & (v[lv].mean(1)[:, 2] < .8)))[f], cnt) / np.maximum(tot, 1e-12) > .5      # the belly: seen only when the vehicle lies on its side
        k = np.where(vis > .02, 1., .22) * np.where(under & (s == 'Hull'), .5, 1) * BOOST.get(n, 1) * np.where(mild & (s == 'Int'), SOFT_SCALE, 1); lo = np.full((cnt, 2), 1e9); np.minimum.at(lo, np.repeat(isl[f], 3), uv[f].reshape(-1, 2)); uv[f] = lo[isl[f]][:, None] + (uv[f] - lo[isl[f]][:, None]) * k[isl[f]][:, None, None]; setuv(o.data, 'UV_Metres', uv); say(s, n, 'pieces', cnt, 'hidden', int((vis <= .02).sum()))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method=os.environ.get('PACK', 'CONCAVE'), scale=True, margin_method='FRACTION', margin=.0006 if s == 'Int' else .0004); bpy.ops.object.mode_set(mode='OBJECT')
    ta = tu = 0
    for n, o in G:
        v, lv, no, sh, _ = geometry(o.data); uv = getuv(o.data, 'UV_Metres'); f = sh == s; e1, e2 = uv[f][:, 1] - uv[f][:, 0], uv[f][:, 2] - uv[f][:, 0]; tu += np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        isl, cnt = islands(lv, uv, f); ISL[n, s] = (isl, cnt); ar = np.linalg.norm(np.cross(v[lv[f][:, 1]] - v[lv[f][:, 0]], v[lv[f][:, 2]] - v[lv[f][:, 0]]), axis=1) / 2; big = ar > np.quantile(ar, .5); w = VIS[n][f] & big; dens = np.median(np.sqrt((np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2)[w] / ar[w])) * SIZE; soft = VIS[n][f] & np.isin(np.array([a.value for a in o.data.attributes['swatch'].data])[f], SOFT); dn = lambda q: np.median(np.sqrt((np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2)[q & big] / ar[q & big])) * SIZE if (q & big).any() else 0; say(s, n, 'pixels per metre %.0f, soft parts %.0f, others %.0f' % (dens, dn(soft), dn(VIS[n][f] & ~soft)))
        o.data.polygons.foreach_set('hide', np.zeros(len(o.data.polygons), bool))
    say(s, 'sheet used %.0f %%' % (tu * 100)); json.dump({'fill': float(tu)}, open(os.path.join(OUT, 'surf_%s.json' % s), 'w'))

# ---- far levels: export_fennek.py only marks cabin parts in the near ones, and leaves boxes without hard edges
for n, d in LODS.items():
    v0, lv0, no0, sh0, mn0 = geometry(d[0].data); f = np.nonzero(sh0 != '')[0]; tree = BVHTree.FromPolygons([tuple(x) for x in v0], [tuple(int(k) for k in lv0[i]) for i in f])
    for k, o in d.items():
        if k < len(d) - 2: continue      # models with close-up parts have one level more
        me = o.data; v, lv, no, sh, mn = geometry(me); c = v[lv].mean(1); swap = 0
        for i in np.nonzero(np.isin(sh, ('Ext', 'Hull')))[0]:
            j = f[tree.find_nearest(Vector(c[i]))[2]]
            if sh0[j] != 'Int' or (mn[i] in PAINT) != (mn0[j] in PAINT): continue
            q = me.materials.find(mn0[j])
            if q < 0: me.materials.append(bpy.data.materials[mn0[j]]); q = len(me.materials) - 1
            me.polygons[i].material_index = q; swap += 1
        used = {p.material_index for p in me.polygons}
        for i in reversed(range(len(me.materials))):
            if i not in used: me.materials.pop(index=i)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); say(o.name, 'cabin faces', swap)
# ---- lower detail levels: every face goes to the piece of the nearest face that looks the same way
for n, d in LODS.items():
    v0, lv0, no0, sh0, _ = geometry(d[0].data); uv0 = getuv(d[0].data, 'UV_Metres')
    for s in SHEET:
        if (n, s) not in ISL: continue
        isl, cnt = ISL[n, s]; f = np.nonzero(sh0 == s)[0]
        if not len(f): continue
        A = np.zeros((cnt, 4, 2)); order = f[np.argsort(isl[f])]; cut = np.searchsorted(isl[order], np.arange(cnt + 1))
        for i in range(cnt):
            q = order[cut[i]:cut[i + 1]]; X = v0[lv0[q]].reshape(-1, 3).astype('f8'); m = X.mean(0); Y = uv0[q].reshape(-1, 2).astype('f8'); my = Y.mean(0); B = np.linalg.lstsq(X - m, Y - my, rcond=1e-5)[0]; A[i, :3] = B; A[i, 3] = my - m @ B
        tree = BVHTree.FromPolygons([tuple(x) for x in v0], [tuple(int(k) for k in lv0[i]) for i in f])
        for k, o in d.items():
            if not k: continue
            v, lv, no, sh, _ = geometry(o.data); g = np.nonzero(sh == s)[0]; uv = getuv(o.data, 'UV_Metres'); c = v[lv].mean(1)
            for i in g:
                best = None; w = 1e9; nn = no[i]
                for r in (.02, .08, .4):
                    for co, _, j, dist in tree.find_nearest_range(Vector(c[i]), r):
                        cost = dist + .12 * (1 - float(no0[f[j]] @ nn))
                        if cost < w: w = cost; best = j
                    if best is not None: break
                if best is None: best = tree.find_nearest(Vector(c[i]))[2]
                B = A[isl[f[best]]]; uv[i] = v[lv[i]] @ B[:3] + B[3]
            setuv(o.data, 'UV_Metres', np.clip(uv, -4, 4) if not len(g) else uv)
say('lower levels done')
# plain colours: the sheet carries the colour
for n, d in LODS.items():
    for o in d.values():
        mn = geometry(o.data)[4]; q = np.isin(mn, [m for m in MAT2SHEET if m not in PAINT]); a, b = getuv(o.data, 'UVMap'), getuv(o.data, 'UV_Metres'); a[q] = b[q]; setuv(o.data, 'UVMap', a)

# ---- bake; every model stands alone so that it only shades itself
if not NOBAKE:
    home = {}
    for o in list(O):
        if o.type == 'MESH': o.hide_render = o not in BASE.values()
    B = []
    for i, (n, o) in enumerate(BASE.items()): q = O.new('bake_' + n, bare(opened(o))); sc.collection.objects.link(q); q.location.x = 60 * i; q.modifiers.clear(); o.hide_render = True; B.append(q); q.data.uv_layers.active = q.data.uv_layers['UV_Metres']; q.data.uv_layers['UV_Metres'].active_render = True
    img = {}
    for s in SHEET:
        for k in ('A', 'B', 'N'): im = img[s, k] = bpy.data.images.new('surf_%s_%s' % (s, k), SIZE, SIZE, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'
    dummy = bpy.data.images.new('dummy', 16, 16); NODE = {}
    for m in {m for q in B for m in q.data.materials if m}:
        s = MAT2SHEET.get(m.name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; out = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeTexImage'); t.image = dummy; T.nodes.active = t
        if not s:
            L(N('ShaderNodeBsdfTransparent' if m.name in ('Glass', 'Lamp_Glass') else 'ShaderNodeBsdfDiffuse').outputs[0], out.inputs[0]); continue
        def math_(op, a, b=None, clamp=False):
            n_ = N('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
            for i, x in enumerate((a, b)):
                if x is None: continue
                if isinstance(x, (int, float)): n_.inputs[i].default_value = x
                else: L(x, n_.inputs[i])
            return n_.outputs[0]
        def ao(dist): a = N('ShaderNodeAmbientOcclusion'); a.samples = 6; a.inputs['Distance'].default_value = dist; return math_('SUBTRACT', 1, a.outputs['AO'])
        bev = N('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = .004 if s == 'Int' else .006; geo = N('ShaderNodeNewGeometry')
        dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1]); edge = math_('MULTIPLY', math_('SUBTRACT', 1, dot.outputs['Value']), 5, True)
        a = N('ShaderNodeCombineColor'); L(ao(.03 if s == 'Int' else .05), a.inputs[0]); L(edge, a.inputs[1]); L(ao(.35 if s == 'Int' else .6), a.inputs[2])
        at = N('ShaderNodeAttribute'); at.attribute_name = 'swatch'; pz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], pz.inputs[0]); nz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['True Normal'], nz.inputs[0])
        b = N('ShaderNodeCombineColor'); L(math_('DIVIDE', math_('ADD', at.outputs['Fac'], .5), 50), b.inputs[0]); L(math_('DIVIDE', math_('ADD', pz.outputs[2], .0 if True else 0), 2.2, True), b.inputs[1]); L(math_('ADD', math_('MULTIPLY', nz.outputs[2], .5), .5), b.inputs[2])
        em = N('ShaderNodeEmission'); pr = N('ShaderNodeBsdfDiffuse'); L(bev.outputs[0], pr.inputs['Normal']); NODE[m.name] = (T, t, s, a, b, em, pr, out)
    cp = bpy.context.preferences.addons['cycles'].preferences
    for kind in () if 'cpu' in sys.argv else ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):      # -- cpu: slower, but leaves the graphics memory to an open Workbench
        try: cp.compute_device_type = kind; cp.get_devices()
        except Exception: continue
        if any(x.type == kind for x in cp.devices):
            for x in cp.devices: x.use = x.type == kind
            sc.cycles.device = 'GPU'; say('baking on', kind); break
    sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 4; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.render.bake.normal_space = 'TANGENT'
    bpy.ops.object.select_all(action='DESELECT')
    for q in B: q.hide_render = False; q.select_set(True)
    bpy.context.view_layer.objects.active = B[0]; bpy.ops.object.join(); B = [bpy.context.view_layer.objects.active]; B[0].data.uv_layers.active = B[0].data.uv_layers['UV_Metres']; say('joined')      # one by one takes many minutes
    for k, samples in (('A', 8), ('B', 1), ('N', 8)):
        for T, t, s, a, b, em, pr, out in NODE.values():
            t.image = img[s, k]; T.nodes.active = t
            for l in list(out.inputs[0].links) + list(em.inputs[0].links): T.links.remove(l)
            if k == 'N': T.links.new(pr.outputs[0], out.inputs[0])
            else: T.links.new((a if k == 'A' else b).outputs[0], em.inputs[0]); T.links.new(em.outputs[0], out.inputs[0])
        sc.cycles.samples = samples; bpy.ops.object.bake(type='NORMAL' if k == 'N' else 'EMIT'); say('baked', k)
    for (s, k), im in img.items(): im.filepath_raw = os.path.join(OUT, 'surf_%s_%s.png' % (s, k)); im.file_format = 'PNG'; im.save()
    for q in B: O.remove(q)

# ---- write the models again; export_fennek.py left names of its own on what later files used too
def save(col):
    for o in O:
        if o.name in ('Armature',): o.name = 'spare'
    ren = {}
    for o in col.all_objects:
        b = re.sub(r'(\.\d{3})?(_used)*(\.\d{3})?$', '', o.name); b = 'Armature' if o.type == 'ARMATURE' else b
        ren[o] = b
    for o, b in ren.items():
        if o.name == b: continue
        if b in O and O[b] not in ren: O[b].name = b + '_used'
        o.name = b
        if o.name != b: print('SURF NAME', o.name, b)
    f = os.path.join(OUT, col.name + '.fbx'); bpy.context.view_layer.update()
    for o in col.all_objects:
        if o.type == 'MESH' and 'swatch' in o.data.attributes: o.data.attributes.remove(o.data.attributes['swatch'])
        if o.type == 'MESH' and 'UV_Metres' in o.data.uv_layers: o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True
    bpy.ops.export_scene.fbx(filepath=f, collection=col.name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))
    for o in col.all_objects:
        if o.type == 'ARMATURE': o.name = col.name + '_Armature'
for n in LODS: save(bpy.data.collections[n]); say('FBX', n)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'fennek_surface.blend')); say('done')
