"""Places the game's cut branches on the hull: writes Andx_Fennek/tools/foliage.json, which build_addon.py turns into prefabs.
Run: blender -b fennek_functional.blend -P place_foliage.py [-- A1 A2 ...]      (without versions: all)
Positions follow the fitted cover, which already leaves windows, lamps and hatches free. Same result on every run."""
import bpy, json, math, os, random, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import fennek_modes, check_foliage
OUT = os.environ.get('FOLIAGE_OUT') or os.path.join(H, '..', 'Andx_Fennek', 'tools', 'foliage.json')
C, G = 'Assets/Vegetation/Cuttings/', 'Assets/Clutter/Vegetation/Plant/'
# model of the game: bounds (its x, y = along the stem, z), measured in the Workbench
PLANT = {'{23019D56BAE0F496}' + C + 'Corylus_avellana_small_01.xob': ((-.69, -.55, -.27), (.66, 1.31, .77)), '{D748834B49391924}' + C + 'Carpinus_betulus_large_01.xob': ((-1.39, -.43, -.39), (1.51, 2.77, 1.62)),
         '{882D75D7C3B41886}' + C + 'Salix_cinerea_medium_01.xob': ((-1.01, -.20, -.24), (1.02, 2.09, 1.19)), '{549AE1FD8EE85080}' + G + 'Pteridium_aquilinum/c_Pteridium_aquilinum_01.xob': ((-.33, 0, -.33), (.41, .42, .61)),
         '{C25749C79A91AAA1}' + G + 'Coppice/c_coppice_deciduous_small_01.xob': ((-.48, -.09, -.61), (.64, .35, .63)), '{BDC5F5921F51B497}' + C + 'Picea_abies_medium_01.xob': ((-1.14, -.31, -1.39), (1.06, 1.16, 1.20)),
         '{2E479C294C2475E7}' + G + 'Picea_abies/c_picea_abies_mini_01.xob': ((-.45, -.09, -.44), (.46, 1.18, .40)), '{4C49D7FCCB21CB3A}' + C + 'Pinus_sylvestris_medium_01.xob': ((-1.14, -.29, -1.24), (1.15, 1.44, 1.28))}
P = list(PLANT); MIX = {'leaves': (P[0], P[0], P[1], P[2], P[3], P[4]), 'conifer': (P[5], P[5], P[6], P[6], P[7])}
PASSES = ((75, .46, .66), (75, .30, .44), (80, .15, .27))          # number, smallest and largest size of a sprig in metres
ROLES = {'A1': 'GMW', 'A2': 'M2', 'JFST': 'MG3', 'PI': 'MG3', 'PIA2': 'M2'}
O = bpy.data.objects; sc = bpy.context.scene; sc.frame_set(1); R = math.radians
for o in O: o.animation_data_clear()
for n in ('Pivot_FLW_Yaw', 'Pivot_FLW_Elevation', 'Pivot_WS_Yaw', 'Pivot_WS_Elevation'): O[n].constraints.clear()

def up(o):
    while o: yield o; o = o.parent
def verts(L): return np.array([o.matrix_world @ v.co for o in L for v in o.data.vertices]).reshape(-1, 3)
def boxes(L, g): return [(a.min(0) - g, a.max(0) + g) for a in (verts([o]) for o in L)]

SURF = {}
for part in ('Body', 'Door_L', 'Door_R'):
    o = O['Cover_' + part]; o.data.calc_loop_triangles(); v = np.array([o.matrix_world @ x.co for x in o.data.vertices]); SURF[part] = v, np.array([t.vertices for t in o.data.loop_triangles])
_v, _f, _k = [], [], 0
for v, f in SURF.values(): _v += [Vector(x) for x in v]; _f += [tuple(int(i) + _k for i in t) for t in f]; _k = len(_v)
SKIN = BVHTree.FromPolygons(_v, _f); WALL = check_foliage.wall()

def samples(rn, part, density):
    v, f = SURF[part]; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; m = np.cross(b - a, c - a); A = np.linalg.norm(m, axis=1) / 2; ok = A > 1e-7; cum = np.cumsum(np.where(ok, A, 0)); r = np.random.default_rng(rn.randrange(1 << 30))
    n = int(cum[-1] * density); i = np.searchsorted(cum, r.random(n) * cum[-1]); u, w = r.random((2, n)); q = u + w > 1; u[q], w[q] = 1 - u[q], 1 - w[q]
    return a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * w[:, None], m[i] / (2 * A[i, None])

FREE = ('Headlight', 'Lamp_Housing', 'Side_Turn', 'Rear_Lamp', 'Plate_Holder', 'Plate_Rear_Holder', 'Plate_Lamp', 'Rear_Reflector', 'Rear_Fog', 'Rear_Camera', 'Mirror_', 'Marker_', 'Winch_Housing', 'Door_Handle', 'Grille_', 'Cooler_', 'Convoy', 'Coupling', 'Tow_Hitch', 'JF_Camera', 'A2_IR')
class Keep:
    """everything that must stay free on one version of the vehicle"""
    def __init__(s, role, gun):
        fennek_modes.show(role, gun); a2 = fennek_modes.flw(role); out = fennek_modes.OUT[role] + ('Cover_', 'Bolt', 'Mark_') + tuple(g for g in fennek_modes.GUNS if g != gun + '_')
        see = [o for o in O if o.type == 'MESH' and o.users_collection and not o.name.startswith(out)]; yaw, el = O['Pivot_FLW_Yaw' if a2 else 'Pivot_WS_Yaw'], O['Pivot_FLW_Elevation' if a2 else 'Pivot_WS_Elevation']
        lo_hi = boxes([o for o in see if o.name.startswith(FREE)], .04) + boxes([o for o in see if o.name.startswith(('Plate_Holder', 'Plate_Rear_Holder'))], .15) + boxes([o for o in see if o.name.startswith('Glass_')], .05)
        for n in ('Pivot_Hatch_Left', 'Pivot_Hatch_Driver', 'Pivot_FLW_Hatch' if a2 else 'Pivot_Hatch_Gunner', 'Pivot_Reel_Flap'):      # lids on their way
            p = O[n]; L = [o for o in see if p in up(o)]
            if n == 'Pivot_Reel_Flap': lo_hi += boxes(L, .04); continue
            old = p.rotation_euler.x
            for d in (0, 30, 60, 95): p.rotation_euler.x = R(d); bpy.context.view_layer.update(); lo_hi += boxes(L, .02)
            p.rotation_euler.x = old
        bpy.context.view_layer.update()
        lo_hi += [((-2, .80, 1.33), (-.7, 1.95, 1.71)), ((.7, .80, 1.33), (2, 1.95, 1.71)), ((-2, -.45, 1.43), (-1.0, .63, 1.60)), ((1.0, -.45, 1.43), (2, .63, 1.60)), ((-9, -9, -9), (9, 9, .50))]      # side windows, slits, ground
        s.lo, s.hi = (np.array([b[k] for b in lo_hi]) for k in (0, 1)); s.sweep = []
        s.turn(yaw, [o for o in see if yaw in up(o)], el)
        s.eye = None
        if role not in ('PI', 'PIA2'):
            y = O['Pivot_Sensor_Yaw']; s.turn(y, [o for o in see if y in up(o)] + [o for o in see if o.name.startswith('Mast_')]); s.eye = np.array(O['Pivot_Sensor_Tilt'].matrix_world.translation)
    def turn(s, yaw, L, el=None):
        """lowest point of the turning parts at every distance from the axis"""
        c = np.array(yaw.matrix_world.translation); P_ = [verts(L)]
        if el:
            old = el.rotation_euler.x; el.rotation_euler.x = old + R(-5); bpy.context.view_layer.update(); P_.append(verts(L)); el.rotation_euler.x = old; bpy.context.view_layer.update()
        p = np.concatenate(P_); p = p[p[:, 2] > 1.70]; k = (np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) / .05).astype(int); low = np.full(80, 9.)
        np.minimum.at(low, np.clip(k, 0, 79), p[:, 2]); low = np.minimum.reduce([np.roll(low, d) if d <= 0 else np.r_[np.full(d, low[0]), low[:-d]] for d in (-1, 0, 1)]); s.sweep.append((c, low - .03))
    def hits(s, p, box, deep):
        if (np.abs(p[:, 0]) > 1.60).any(): return True
        if ((p[:, None] > s.lo) & (p[:, None] < s.hi)).all(2).any(): return True
        if ((np.abs(p[:, 0]) < .80) & (p[:, 1] > 1.6) & (p[:, 2] > 1.46 - .09 * (p[:, 1] - 1.7))).any(): return True      # the driver looks over the bonnet
        for y in (1.44, -1.40):
            if ((np.hypot(p[:, 1] - y, p[:, 2] - .5) < .62) & (np.abs(p[:, 0]) > .7)).any(): return True      # wheels
        for c, low in s.sweep:
            if (p[:, 2] > low[np.clip((np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) / .05).astype(int), 0, 79)]).any(): return True
        if s.eye is not None:      # the sensor looks a little downwards in every direction
            if (p[:, 2] > s.eye[2] - .09 - .11 * np.hypot(p[:, 0] - s.eye[0], p[:, 1] - s.eye[1])).any(): return True
        if (p[:, 2] > 2.05).any(): return True
        for q in box[(box[:, 1] > -1.05) & (box[:, 1] < 1.98) & (box[:, 2] < 1.80) & (np.abs(box[:, 0]) < 1.25)]:      # nothing grows into the cabin
            near, m, _, _ = SKIN.find_nearest(Vector(q))
            if (Vector(q) - near).dot(m) < -(min(deep, .045) if abs(m[0]) > .6 else deep): return True      # doors and side walls are thin, whatever the sprig grows on
        return check_foliage.inside(WALL, box, .02) > 0

BALL = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)], float); BOX = np.array([(x, y, z) for x in np.linspace(-1, 1, 5) for y in np.linspace(-1, 1, 9) for z in np.linspace(-1, 1, 5)]); BALL /= np.maximum(np.linalg.norm(BALL, axis=1), 1)[:, None]
def grow(rn, keep, kind, part, passes):
    pts, nor = samples(rn, part, 260); bare = np.ones(len(pts), bool); done = []
    for count, small, large in passes:
        todo = [i for i in range(len(pts))]; rn.shuffle(todo); k = 0
        for i in todo:
            if k >= count: break
            if not bare[i]: continue
            best = None; near = [i, *(j for j in rn.sample(todo, 12) if bare[j])][:3]          # the best of a few places
            for t in range(18):
                p, m = pts[near[t % len(near)]], nor[near[t % len(near)]]
                name = rn.choice(MIX[kind]); lo, hi = (np.array(q) for q in PLANT[name]); size = rn.uniform(small, large); s = size / max(hi - np.minimum(lo, 0)); mid = (lo + hi) / 2 * s; half = (hi - lo) / 2 * s
                if m[2] > .6: g = np.array([rn.uniform(-.8, .8), rn.choice((-1, -1, -1, .6)), 0])          # roof and bonnet: swept back
                else: g = np.array([0, rn.uniform(-1, .5), rn.choice((.9, .5, .1, -.7))]) + np.array([rn.uniform(-.8, .8), 0, 0]) * (abs(m[1]) > .6)
                g = g - m * g.dot(m); d = g / max(np.linalg.norm(g), 1e-6) + m * rn.uniform(.05, .40); d /= np.linalg.norm(d)
                f = m + np.array([rn.uniform(-.5, .5) for _ in range(3)]); f -= d * f.dot(d); f /= np.linalg.norm(f)      # the leafy side faces outwards
                x = np.cross(d, f); base = p + m * rn.choice((0, .03, .06, .09) if part != 'Body' or (abs(p[0]) > .85 and -1.25 < p[1] < 1.1) else (-.03, -.05, -.09) if kind == 'leaves' else (-.06, -.02, .03, .07, .11)) - d * size * .3 - d * min(lo[1], 0) * s * .5
                M = np.stack([x, d, f], 1)          # columns: the plant's x, y (stem), z in vehicle axes
                q = base + (mid + BALL * half * .88) @ M.T; door = part != 'Body' or (abs(p[0]) > .85 and -1.25 < p[1] < 1.1)          # the doors and the walls beside them are thin: stricter there
                if keep.hits(q, base + (mid + BOX * half * (1 if door else .95)) @ M.T, .045 if door else .075): continue
                rel = (pts - base) @ M - mid; new = (((rel / (half * .62 + .02)) ** 2).sum(1) < 1) & bare
                if best is None or new.sum() > best[0]: best = new.sum(), new, name, base, M, s
            if best and best[0] > 0: bare &= ~best[1]; done.append(best[2:]); k += 1
    print('  ', kind, part, len(done), 'sprigs, covered %d%%' % (100 * (1 - bare.mean())), {n: round(100 * (1 - bare[q].mean())) for n, q in (('top', nor[:, 2] > .6), ('side low', (abs(nor[:, 0]) > .6) & (pts[:, 2] < 1.1)), ('side high', (abs(nor[:, 0]) > .6) & (pts[:, 2] >= 1.1)), ('ends', abs(nor[:, 1]) > .6)) if q.any()}, 'lowest %.2f' % pts[:, 2].min()); return done

def entry(e, inv=None):
    """into the axes of the game: x right, y up, z forward"""
    name, base, M, s = e
    if inv is not None: q = np.array(inv.to_3x3()); base = np.array(inv @ Vector(base)); M = q @ M
    S = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float); K = S @ M
    if np.linalg.det(K) < 0: K[:, 0] *= -1          # the game is left-handed
    p = S @ base
    pitch = math.asin(max(-1, min(1, -K[1, 2]))); yaw = math.atan2(K[0, 2], K[2, 2]); roll = math.atan2(K[1, 0], K[1, 1])      # K = Y(yaw) X(pitch) Z(roll)
    return [name, *(round(float(c), 3) for c in p), *(round(math.degrees(a), 1) for a in (-pitch, yaw, -roll)), round(float(s), 3)]     # the engine turns X and Z the other way (measured in the game)

want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(ROLES); D = json.load(open(OUT)) if os.path.isfile(OUT) else {}
for role in want:
    print('VERSION', role); keep = Keep(role, ROLES[role])
    for kind in MIX:
        rn = random.Random(f'{role} {kind}'); D[f'{role}_{kind}'] = [entry(e) for e in grow(rn, keep, kind, 'Body', PASSES)]
        if role == 'A1':
            for t in 'LR': D[f'Door_{t}_{kind}'] = [entry(e, O['Pivot_Door_' + t].matrix_world.inverted()) for e in grow(rn, keep, kind, 'Door_' + t, ((14, .36, .55), (16, .24, .36), (20, .14, .24)))]
json.dump(dict(sorted(D.items())), open(OUT, 'w', newline='\n'), indent=0, separators=(',', ':')); print('FOLIAGE', {k: len(v) for k, v in D.items()})
