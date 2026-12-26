"""High quality Cycles pictures of the exported game model in a real landscape (Poly Haven, CC0, see render_assets/SOURCES.txt).
Run: blender -b --factory-startup -P render_hq.py -- outside|inside|<view> [width] [samples] [suffix]"""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)); X = os.environ.get('HQ_EXPORT') or os.path.join(H, 'export'); A = os.path.join(H, 'render_assets')
sys.path.insert(0, H); import fennek_look
args = sys.argv[sys.argv.index('--') + 1:]
view = args[0]; width = int(args[1]) if len(args) > 1 else 960; samples = int(args[2]) if len(args) > 2 else 48; suffix = args[3] if len(args) > 3 else ''
# position, target, focal length, aspect, exposure, focus distance, f-stop
VIEWS = {
    'outside': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 9, 0.0, None, 5.6),
    'inside': ((0, .74, 1.47), (.05, 1.7, 1.17), 17, 3 / 2, 1.3, None, 0),
    'inside_b': ((-.05, -.42, 1.46), (.06, 1.6, 1.14), 16, 3 / 2, 1.3, None, 0),
    # pictures for the user guide
    'mast': ((-7.6, 4.6, 1.9), (-.35, -.35, 1.75), 42, 16 / 10, 0, None, 8),
    'hatches': ((-3.9, 5.7, 4.0), (-.10, .75, 1.35), 40, 16 / 10, 0, None, 8),
    'reel': ((-2.0, -4.7, 1.5), (-.72, -2.4, .72), 45, 16 / 10, 0, None, 8),
    'tripod': ((-1.0, -11.2, 2.2), (-1.9, -3.6, .95), 42, 16 / 10, 0, None, 8),
    'winch': ((-2.3, 7.3, 1.45), (.25, 3.3, .78), 48, 16 / 10, 0, None, 8),
    'sign': ((-1.35, 5.1, 1.35), (-.22, 2.75, .93), 60, 16 / 10, 0, None, 8),
    'doors': ((-5.2, 3.3, 1.7), (-.75, .25, 1.0), 40, 16 / 10, .3, None, 8),
    'weapon_GMW': ((-1.5, 3.2, 2.65), (.36, .45, 2.0), 66, 16 / 10, 0, None, 8),
    'weapon_MG3': ((-1.5, 3.2, 2.65), (.36, .45, 2.0), 66, 16 / 10, 0, None, 8),
    'weapon_M2': ((-1.7, 3.9, 2.85), (.45, .75, 2.18), 62, 16 / 10, 0, None, 8),      # M2 = 1A2
    'a2_front': ((-4.6, 8.2, 1.9), (-.05, .35, 1.25), 46, 16 / 10, 0, None, 5.6),
    'a2_rear': ((3.9, -7.4, 2.5), (.05, -.5, 1.25), 44, 16 / 10, 0, None, 5.6),
    'a2_GMW': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'a2_MG3': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'a2_M2': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'a2_Tropentarn': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'a1_MG3': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'a2_MG5': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'jfst_MG3': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'jfst_GMW': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'pi_MG3': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'pia2_M2': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'jfst_mast_MG3': ((-6.6, 7.2, 1.9), (-.2, .1, 1.75), 40, 16 / 10, 0, None, 8),
    'jfst_rear_MG3': ((2.6, -7.0, 2.2), (0, -1.0, 1.45), 42, 16 / 10, 0, None, 8),
    'pi_roof_MG3': ((-3.9, -4.3, 3.7), (-.45, -.9, 1.7), 44, 16 / 10, 0, None, 8),
    'weapon_MG5': ((-1.7, 3.9, 2.85), (.45, .75, 2.18), 62, 16 / 10, 0, None, 8),
    'paint_Green': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'paint_Tropentarn': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'paint_Winter': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, -.4, None, 5.6),
    'paint_Flecktarn': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'cover': ((-5.6, 7.6, 1.75), (-.12, .15, 1.12), 44, 16 / 10, 0, None, 5.6),
    'bosa': ((-3.75, 6.45, .80), (-2.55, 5.38, .34), 40, 16 / 10, 0, None, 8),
    'inside_console': ((-.44, -.14, 1.44), (-.42, .6, 1.24), 21, 3 / 2, 1.3, None, 0),
    'inside_commander': ((.44, -.14, 1.44), (.42, .6, 1.24), 21, 3 / 2, 1.3, None, 0),
}
pos, target, lens, aspect, exposure, focus, fstop = VIEWS[view]; pos = Vector(pos); target = Vector(target); inside = view.startswith('inside')

bpy.ops.wm.read_homefile(use_empty=True); sc = bpy.context.scene; O = bpy.data.objects
def load(n, M=None):
    s = set(O); bpy.ops.import_scene.fbx(filepath=os.path.join(X, n + '.fbx')); new = [o for o in O if o not in s]
    bpy.context.view_layer.update()
    if M is not None:
        for o in [o for o in new if o.parent not in new]: o.matrix_world = M @ o.matrix_world
        bpy.context.view_layer.update()
    return new
at = lambda a, b: Matrix.Translation(a.matrix_world @ a.pose.bones[b].head)
arm = lambda L: next(o for o in L if o.type == 'ARMATURE')
body = arm(load('Fennek_Body')); JF = view.startswith('jfst'); PI = view.startswith('pi'); A2 = view.startswith(('a2_', 'pia2_')) or view in ('weapon_M2', 'weapon_MG5'); GUN = view.split('_')[-1] if view[-3:] in ('GMW', 'MG3', 'MG5', '_M2') else 'M2' if A2 else 'GMW'
load('Fennek_A2_Kit' if A2 else 'Fennek_JFST_Kit' if JF else 'Fennek_A1_Kit'); PI and load('Fennek_PI_Kit'); tur = arm(load('Fennek_FLW' if A2 else 'Fennek_Turret', at(body, 'v_turret_slot'))); load('Fennek_' + GUN, at(tur, 'v_weapon_slot'))
def turn(a, b, axis, deg=0, move=0):
    p = a.pose.bones[b]; p.rotation_mode = 'XYZ'; p.rotation_euler['XYZ'.index(axis)] += math.radians(deg); p.location['XYZ'.index(axis)] += move / a.matrix_world.to_scale()[0]; bpy.context.view_layer.update()
sensor_at = at(body, 'v_sensor_slot'); up = Matrix.Translation((0, 0, .88 if view == 'mast' or view.startswith('jfst_mast') else 0)); sensor_at = up @ sensor_at
if not PI: load('Fennek_Mast', up @ at(body, 'v_mast_lift'))
if view == 'hatches': turn(body, 'v_hatch_driver', 'X', 95); turn(body, 'v_hatch_left', 'X', 95); turn(tur, 'v_hatch_gunner', 'X', 95)
if view == 'doors': turn(body, 'v_door_l01', 'Z', 70)
if view in ('reel', 'tripod'): turn(body, 'v_reel_flap', 'X', 85)
def cable(a, b, n, sag=True):
    a, b = Vector(a), Vector(b); q = [a.lerp(b, i / n) for i in range(n + 1)]
    if sag: q = [q[0]] + [Vector((p.x + .12 * math.sin(i * 1.9), p.y + .10 * math.cos(i * 2.3), .035)) for i, p in enumerate(q[1:-1])] + [q[-1]]
    for u, v in zip(q, q[1:]): load('Fennek_Cable', Matrix.Translation(u) @ (v - u).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((1, (v - u).length, 1, 1)))
if view == 'tripod':
    tm = Matrix.Translation((-3.3, -5.6, .02)) @ Matrix.Rotation(math.radians(-150), 4, 'Z'); load('Fennek_Tripod', tm); sensor_at = tm @ Matrix.Translation((0, 0, 1.05)); drum = [(-.74, -2.585, .69), (-.74, -2.67, .47), (-.74, -2.9, .02)]; cable(drum[0], drum[1], 1, False); cable(drum[1], drum[2], 1, False); cable(drum[2], tm @ Vector((.03, -.40, .02)), 5)
if view == 'bosa': load('Fennek_BoSA', Matrix.Translation((-2.55, 5.35, .055)) @ Matrix.Rotation(math.radians(100), 4, 'Z'))
if view == 'winch':
    hook = Vector((.6, 6.4, .55)); load('Fennek_Hook', Matrix.Translation(hook) @ (hook - Vector((.19, 2.82, .80))).to_track_quat('Y', 'Z').to_matrix().to_4x4()); cable((.19, 2.82, .80), hook, 1, False)
if not PI: load('Fennek_Sensor_BAA2' if JF else 'Fennek_Sensor', sensor_at)
if view == 'cover': load('Fennek_Cover'); load('Fennek_Cover_Door_L', at(body, 'v_door_l01')); load('Fennek_Cover_Door_R', at(body, 'v_door_r01'))
for w in ('l01', 'r01', 'l02', 'r02'):
    load('Fennek_Wheel', at(body, 'v_wheel_' + w) @ (Matrix.Rotation(math.pi, 4, 'Z') if w[0] == 'l' else Matrix()))
for o in list(O):
    if o.type == 'MESH' and not o.name.split('.')[0].endswith('_LOD0'): bpy.data.objects.remove(o)

# ---- materials: game textures plus normal maps and slightly rounded edges
if JF or PI: fennek_look.TEX['Sign_Symbol'] = ('Signs/Symbol_%s_BCA' % ('Artillery' if JF else 'Engineers'), None, 0)
fennek_look.dress()
bsdf = lambda m: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def game_normal(m, tex):
    """NMO texture (normal XY, metalness, occlusion) -> normal with rounded edges."""
    T = m.node_tree; N = T.nodes; L = T.links; p = bsdf(m); bev = N.new('ShaderNodeBevel'); bev.samples = 6; bev.inputs[0].default_value = .004
    if tex:
        i = N.new('ShaderNodeTexImage'); i.image = fennek_look.img(tex, 'Non-Color'); s = N.new('ShaderNodeSeparateColor'); c = N.new('ShaderNodeCombineColor'); n = N.new('ShaderNodeNormalMap')
        L.new(i.outputs[0], s.inputs[0]); L.new(s.outputs[0], c.inputs[0])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(s.outputs[1], inv.inputs[1]); L.new(inv.outputs[0], c.inputs[1]); c.inputs[2].default_value = 1
        L.new(c.outputs[0], n.inputs['Color']); L.new(n.outputs[0], bev.inputs['Normal']); L.new(s.outputs[2], p.inputs['Metallic'])
    L.new(bev.outputs[0], p.inputs['Normal'])
for m in bpy.data.materials:
    n = m.name.split('.')[0]
    if not m.use_nodes: continue
    p = bsdf(m); T = m.node_tree
    if n in ('Paint_Exterior', 'Paint_Exterior_Int'):
        i = T.nodes.new('ShaderNodeTexImage'); i.image = fennek_look.img('Fennek_Paint_%s_BCR' % (view[6:] if view.startswith('paint_') else 'Tropentarn' if view == 'a2_Tropentarn' else 'Flecktarn')); T.links.new(i.outputs[0], p.inputs['Base Color']); T.links.new(i.outputs[1], p.inputs['Roughness']); game_normal(m, 'Fennek_Paint_NMO')
    elif n in ('Vehicle_Parts', 'Vehicle_Parts_Int', 'Vehicle_Parts_Clean', 'Vehicle_Lens'): game_normal(m, 'Fennek_Parts_NMO')
    elif n.startswith('Gun_') and n[4:] in ('M2', 'MG3', 'MG5', 'GMW'): i = next(q for q in T.nodes if q.type == 'TEX_IMAGE'); T.links.new(i.outputs[1], p.inputs['Roughness']); game_normal(m, 'Fennek_Gun_%s_NMO' % n[4:])
    elif n == 'Glass':
        # thin armoured glass: mostly see-through, reflects at flat angles, lets light into the cabin
        m.surface_render_method = 'BLENDED'; T.nodes.clear(); out = T.nodes.new('ShaderNodeOutputMaterial'); mix = T.nodes.new('ShaderNodeMixShader'); tr = T.nodes.new('ShaderNodeBsdfTransparent'); gl = T.nodes.new('ShaderNodeBsdfGlossy'); f = T.nodes.new('ShaderNodeFresnel')
        g_ = T.nodes.new('ShaderNodeNewGeometry'); r_ = T.nodes.new('ShaderNodeMapRange'); r_.inputs['To Min'].default_value = 1.5; r_.inputs['To Max'].default_value = 1 / 1.5; T.links.new(g_.outputs['Backfacing'], r_.inputs['Value']); T.links.new(r_.outputs[0], f.inputs[0])      # thin pane: same reflection from both sides
        tr.inputs[0].default_value = (.86, .92, .90, 1) if inside else (.55, .63, .61, 1); gl.inputs['Roughness'].default_value = .02
        T.links.new(f.outputs[0], mix.inputs[0]); T.links.new(tr.outputs[0], mix.inputs[1]); T.links.new(gl.outputs[0], mix.inputs[2]); T.links.new(mix.outputs[0], out.inputs[0])

if os.environ.get('HQ_SAVE'):      # only the assembled vehicle, to look at in Blender
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, os.environ['HQ_SAVE'])); print('HQ stage saved'); sys.exit()

# ---- landscape: panorama turned so that the vehicle stands on the farm track
TRACK_U = .28            # where the track leaves the panorama (0..1)
yaw = math.radians(float(os.environ.get('HQ_YAW', '0' if inside else {'reel': '-20', 'tripod': '-20', 'jfst_rear_MG3': '-20', 'pi_roof_MG3': '-20', 'winch': '180', 'sign': '180'}.get(view, '160'))))
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; T = world.node_tree; bg = next(n for n in T.nodes if n.type == 'BACKGROUND')
env = T.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(A, 'ehingen_hillside_%s.hdr' % os.environ.get('HQ_SKY', '8k'))); mp = T.nodes.new('ShaderNodeMapping'); tc = T.nodes.new('ShaderNodeTexCoord')
T.links.new(tc.outputs['Generated'], mp.inputs[0]); T.links.new(mp.outputs[0], env.inputs[0]); T.links.new(env.outputs[0], bg.inputs[0]); mp.inputs['Rotation'].default_value[2] = yaw; bg.inputs[1].default_value = 1

random.seed(4)
tex = lambda n, cs: (lambda i: (setattr(i.colorspace_settings, 'name', cs), i)[1])(bpy.data.images.load(os.path.join(A, 'grass_path_2_%s_4k.jpg' % n)))
def rut(x): return min(abs(abs(x) - .98), 1.2)          # distance from the wheel tracks
def height(x, y):
    from mathutils import noise
    d = rut(x); edge = max(0, abs(x) - 1.7)
    return -.045 * max(0, 1 - (d / .32) ** 2) + .02 * noise.noise((x * .9, y * .5, 0)) * min(1, d * 2) + .05 * min(edge, 1.2) * (1 + .5 * noise.noise((x * .4, y * .4, 3))) + .04
R = 26; step = .1; nx = int(2 * R / step)
def grid():
    xs = [-R + i * .2 for i in range(int(2 * R / .2) + 1)]; v = [(x, y, height(x, y) - .04) for y in xs for x in xs]; k = len(xs)
    f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(k - 1) for i in range(k - 1)]
    me = bpy.data.meshes.new('ground'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = O.new('ground', me); sc.collection.objects.link(o); return o
g = grid(); m = bpy.data.materials.new('ground'); g.data.materials.append(m); m.use_nodes = True; T = m.node_tree; N = T.nodes; L = T.links; p = bsdf(m); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
geo = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.4, .4, .4); L.new(geo.outputs['Position'], mp.inputs[0]); im = {}
for n, cs in (('diff', 'sRGB'), ('nor_gl', 'Non-Color'), ('rough', 'Non-Color'), ('disp', 'Non-Color')): im[n] = N.new('ShaderNodeTexImage'); im[n].image = tex(n, cs); L.new(mp.outputs[0], im[n].inputs[0])
hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = 1.15; hsv.inputs['Value'].default_value = 1.0; tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1
col = [i for i in tint.inputs if i.type == 'RGBA']; L.new(im['diff'].outputs[0], hsv.inputs['Color']); L.new(hsv.outputs[0], col[0]); col[1].default_value = (1.0, .86, .66, 1); L.new([o for o in tint.outputs if o.type == 'RGBA'][0], p.inputs['Base Color']); L.new(im['rough'].outputs[0], p.inputs['Roughness'])
nm = N.new('ShaderNodeNormalMap'); nm.space = 'WORLD'; L.new(im['nor_gl'].outputs[0], nm.inputs['Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .03; L.new(im['disp'].outputs[0], bp.inputs['Height']); L.new(nm.outputs[0], bp.inputs['Normal']); L.new(bp.outputs[0], p.inputs['Normal'])
# the modelled ground fades into the photographed ground
cam_d = N.new('ShaderNodeVectorMath'); cam_d.operation = 'LENGTH'; L.new(geo.outputs['Position'], cam_d.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 13; mr.inputs['From Max'].default_value = 24; L.new(cam_d.outputs['Value'], mr.inputs['Value'])
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])

def tuft(name, hgt, dry):
    v = []; f = []
    for _ in range(34):
        a = random.uniform(0, 6.28); r = random.random() ** .7 * .11; x, y = r * math.cos(a), r * math.sin(a); h = hgt * random.uniform(.45, 1); lean = random.uniform(.15, .8) * h; b = random.uniform(0, 6.28); w = random.uniform(.0022, .0045); dx, dy = -math.sin(b) * w, math.cos(b) * w; k = len(v)
        for t in (0, .4, .75): s = 1 - t * .6; cx, cy = x + math.cos(b) * lean * t * t, y + math.sin(b) * lean * t * t; v += [(cx - dx * s, cy - dy * s, h * t * (1 - .15 * t)), (cx + dx * s, cy + dy * s, h * t * (1 - .15 * t))]
        v.append((x + math.cos(b) * lean, y + math.sin(b) * lean, h * .85)); f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 6)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); m = bpy.data.materials.get('blade%d' % dry)
    if not m:
        m = bpy.data.materials.new('blade%d' % dry); m.use_nodes = True; T = m.node_tree; p = bsdf(m); inf = T.nodes.new('ShaderNodeObjectInfo'); r = T.nodes.new('ShaderNodeValToRGB'); c = ((.075, .105, .022, 1), (.17, .17, .05, 1)) if not dry else ((.26, .20, .09, 1), (.40, .31, .15, 1))
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = c; T.links.new(inf.outputs['Random'], r.inputs[0]); T.links.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .6
        tl = T.nodes.new('ShaderNodeBsdfTranslucent'); T.links.new(r.outputs[0], tl.inputs[0]); a = T.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = .35; o = next(n for n in T.nodes if n.type == 'OUTPUT_MATERIAL'); T.links.new(p.outputs[0], a.inputs[1]); T.links.new(tl.outputs[0], a.inputs[2]); T.links.new(a.outputs[0], o.inputs[0])
    me.materials.append(m); return me
from mathutils import noise
SHORT = [tuft('s%d' % i, .07, i % 2) for i in range(6)]; TALL = [tuft('t%d' % i, .24, i % 3 > 0) for i in range(9)]
count = 0; view_dir = (target - pos).to_2d().normalized(); grass = bpy.data.collections.new('grass'); sc.collection.children.link(grass)
for _ in range(90000 if not inside else 30000):
    r = 22 * math.sqrt(random.random()); a = random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a); ax = abs(x); q = Vector((x, y)) - pos.to_2d()
    if q.length < 1.3 or q.normalized().dot(view_dir) < .70: continue
    patch = noise.noise((x * .7, y * .7, 9))
    if ax < 1.7: ok = rut(x) > .36 and patch > .05 and random.random() < .55; pool = SHORT
    else: ok = random.random() < min(1, (ax - 1.55) * 1.1 + patch * .5); pool = SHORT if ax < 2.1 or random.random() < .35 else TALL
    if not ok or view == 'bosa' and math.hypot(x + 2.55, y - 5.35) < .95: continue
    if any(abs(ax - 1.15) < .32 and abs(y - wy) < .4 for wy in (-1.44, 1.44)): continue
    o = O.new('g', random.choice(pool)); s = random.uniform(.7, 1.3); o.location = (x, y, height(x, y) - .045); o.rotation_euler = (random.uniform(-.1, .1), random.uniform(-.1, .1), random.uniform(0, 6.28)); o.scale = (s, s, s * random.uniform(.8, 1.1)); grass.objects.link(o); count += 1
print('HQ grass tufts', count)

if inside:      # weak cabin lamps so that the lower cabin does not drown in black
    for q, e in (((0, .1, 1.60), 9), ((-.25, .80, 1.60), 7), ((.30, .85, 1.60), 7)):
        l = O.new('lamp', bpy.data.lights.new('lamp', 'POINT')); l.data.energy = e; l.data.color = (1, .93, .82); l.data.shadow_soft_size = .2; l.location = q; l.visible_camera = False; sc.collection.objects.link(l)

# ---- camera and render settings
c = O.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.location = pos; c.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_start = .02
c.data.dof.use_dof = not inside; c.data.dof.focus_distance = focus or (pos - (Vector((-1.0, 2.2, 1.0)) if view in ('outside', 'cover') or view.startswith('paint_') else target)).length; c.data.dof.aperture_fstop = fstop or 8
sc.render.resolution_x = width; sc.render.resolution_y = int(width / aspect); sc.render.engine = 'CYCLES'; cy = sc.cycles
P = bpy.context.preferences.addons['cycles'].preferences
for kind in ('CUDA', 'OPTIX'):      # OptiX compiles for minutes on first use
    try: P.compute_device_type = kind; P.refresh_devices()
    except TypeError: continue
    gpus = [d for d in P.devices if d.type == kind]
    if gpus:
        for d in P.devices: d.use = d.type == kind
        cy.device = 'GPU'; print('HQ device', kind, [d.name for d in gpus]); break
cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .015; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'ACCURATE'; cy.max_bounces = 10; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False
sc.render.use_persistent_data = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure + float(os.environ.get('HQ_EV', '0'))
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(H, 'renders', 'hq_' + view + suffix + '.png'); bpy.ops.render.render(write_still=True); print('HQ saved', sc.render.filepath)
