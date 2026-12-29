"""Close-up parts of the outside, only for the nearest detail level (issue 20). Run by build_fennek_functional.py after all other parts, in a namespace of its own. After the scripts of the KAT1 and the LKW 2t mil.
Every part here carries 'fine'; the part it takes the place of carries 'coarse' and stays in the farther levels, which stay as light as before. Colliders, lamps, live mirrors, covers and wrecks are still made from the coarse parts, so a fine part must stay within 2 cm of the one it replaces.
A fine part hangs on the same pivot as the part it replaces, and its name begins like that one's: export_fennek.py sorts by name. Shapes after photos 01, 20, 26 and 34 in full size; what they do not show is listed in docs/technical.md under Estimates."""
import random
bpy.context.view_layer.update()
OLD = {o.name: o for o in O if o.type == 'MESH' and o.users_collection}
CLEAR = mat('Lamp_Glass', (.75, .78, .78), .05); _b = next(n for n in CLEAR.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _b.inputs['Alpha'].default_value = .18; CLEAR.surface_render_method = 'BLENDED'
V3 = lambda *a: Vector(a); PI = math.pi


def put(o, *old):
    """marks a finished part (corners in world coordinates) and hangs it on the pivot of the first part it replaces"""
    p = OLD[old[0]].parent if old else root; o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o['fine'] = 1
    return o


def gone(*old):
    for n in old: OLD[n]['coarse'] = 1


def smooth(o, angle=35):
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angle)); return o


def join(name, parts, m, *old, keep=False, open_=False):
    """(corners, faces) of many pieces in one mesh; not mesh(): it would weld pieces that touch"""
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o); b = bmesh.new(); b.from_mesh(me)
    if not open_: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me); b.free()
    if not keep: gone(*old)
    return put(smooth(o), *old)


def turned(prof, c, d, n=16):
    """turned piece about the direction d; prof: (radius, height). The end that lies on a surface needs no lid"""
    q = V3(*d).to_track_quat('Z', 'Y'); k = len(prof); v = [V3(*c) + q @ V3(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), h) for i in range(n) for r, h in prof]
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]


def rect(a, b, r=.01, n=4): return [V3(p[0], p[1], 0) for p in _rnd([(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])], r, n)]
def _rnd(P, r, n):
    out = []
    for i, p in enumerate(P):
        p, a, c = (V3(*q, 0) for q in (p, P[i - 1], P[(i + 1) % len(P)])); u, w = (a - p).normalized() * r, (c - p).normalized() * r
        out += [(p + u * (1 - math.sin(t)) + w * (1 - math.cos(t)))[:2] for t in (PI / 2 * k / n for k in range(n + 1))]
    return out


def frame(out, up): out = V3(*out).normalized(); up = V3(*up); up = (up - out * up.dot(out)).normalized(); return up.cross(out), up, out
def loft(loops, cap=(True, True)):
    n = len(loops[0]); return [V3(*p) for q in loops for p in q], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(loops) - 1) for i in range(n)] + ([tuple(range(n))] if cap[0] else []) + ([tuple(range((len(loops) - 1) * n, len(loops) * n))] if cap[1] else [])
def slab(c, out, up, w, h, t, r=.004, edge=.0015, n=3):
    """plate with round corners and a broken edge: w across, h along up, t along out"""
    u, up, out = frame(out, up); c = V3(*c)
    return loft([[c + u * p.x + up * p.y + out * z for p in rect((w[0] + d, w[1] - d), (h[0] + d, h[1] - d), max(r - d, .0004), n)] for d, z in ((0, t[0]), (0, t[1] - edge), (edge * .3, t[1] - edge * .3), (edge, t[1]))])


def rope(pts, rad, n=12, taper=None, closed=False, lay=None):
    """round bar; taper: function of the place 0..1 along it; lay: twist per metre of a rope with six strands"""
    P = [V3(*p) for p in pts]; P = [p for i, p in enumerate(P) if not i or (p - P[i - 1]).length > 1e-5]; k = len(P); v = []; up = None; way = 0
    for i, p in enumerate(P):
        a, b = P[(i - 1) % k] if closed or i else p, P[(i + 1) % k] if closed or i < k - 1 else p; d = (b - a).normalized()
        if up is None: up = d.orthogonal().normalized()
        up = (up - d * up.dot(d)).normalized(); w = d.cross(up); way += (p - P[i - 1]).length if i else 0; r = rad * (taper(i / (k - 1)) if taper else 1); t = way * lay if lay else 0
        v += [p + (up * math.cos(2 * PI * j / n + t) + w * math.sin(2 * PI * j / n + t)) * (r * (1 - .13 * (j % 3 == 0)) if lay else r) for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k if closed else k - 1) for j in range(n)]
    return v, f if closed else f + [tuple(range(n)), tuple(range((k - 1) * n, k * n))]


def fine_path(pts, step):
    """the same line with points at equal steps"""
    P = [V3(*p) for p in pts]; out = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, round((b - a).length / step)); out += [a.lerp(b, (i + 1) / n) for i in range(n)]
    return out


def swept(pts, prof, out, closed=True, away=None):
    """profile along a line; prof: (across, outwards); out: direction or one per point; away: point on the side where across is negative"""
    P = [V3(*p) for p in pts]; n, k = len(P), len(prof); N = [V3(*q).normalized() for q in out] if isinstance(out, list) else [V3(*out).normalized()] * n; W_ = []
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); w = (b - a).normalized().cross(N[i]).normalized()
        W_.append(-w if away is not None and w.dot(p - V3(*away)) < 0 else w)
    v = [p + W_[i] * x + N[i] * h for i, p in enumerate(P) for x, h in prof]
    f = [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n if closed else n - 1) for j in range(k)]
    return v, f + ([] if closed else [tuple(range(k)), tuple(range((n - 1) * k, n * k))])


hexed = lambda c, d, r=.008, h=.006: [turned([(r * 1.45, 0), (r * 1.45, h * .2), (r * .6, h * .25)], c, d, 16), turned([(r, h * .2), (r, h * .86), (r * .84, h * 1.05)], c, d, 6)]
screw = lambda c, d, r=.005: turned([(r, 0), (r, r * .4), (r * .8, r * .75), (r * .4, r * .75), (r * .3, r * .4)], c, d, 12)
at = lambda o, p: o.matrix_world @ V3(*p)      # place in the part's own frame
SD = ((-1, 'L'), (1, 'R')); uxz = lambda z: 1.275 - .451 * (z - BELT)
def on_side(s, y, z, h=0):
    """point on the side of the hull, h above it"""
    return V3(s * (uxz(z) + h * .91), y, z + h * .41) if z > BELT else V3(s * (sx(z) + h), y, z - h * .07)
out_side = lambda s, z: V3(s * .91, 0, .41).normalized() if z > BELT else V3(s, 0, -.073).normalized()

# ---- screws of the armour: domed head on a flat washer; one mesh for each pivot
G = {}
for o in OLD.values():
    if o.name.startswith(('Bolt_Hull', 'Bolt_Roof', 'Bolt_Windscreen', 'Bolt_Side', 'Bolt_Slit')): G.setdefault((o.parent.name, o.name.split('_')[1].rstrip('LR0123456789')), []).append(o)
for (p, kind), L in G.items():
    big = 1.7 if kind == 'Hull' else 1.35
    join('Bolt_Fine_%s_%s' % (kind, p), [turned([(big * r, 0), (big * r - .0008, .0016), (.95 * r, .0019), (.62 * r, .0060)], o.matrix_world.translation, o.matrix_world.to_3x3() @ V3(0, 0, 1), 12) for o in L for r in [o.scale.x]], GREEN, *[o.name for o in L])

# ---- rubber lip with round corners around the panes
for tag, (quad, o_, sd) in WINDOWS.items():
    if 'Gasket_' + tag not in OLD or 'Glass_' + tag not in OLD: continue
    g = OLD['Glass_' + tag]; k = len(g.data.vertices) // 2; q = [V3(*c) for c in quad]; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); n = V3(n.x * sd, n.y, n.z); c = sum((g.matrix_world @ v.co for v in g.data.vertices), V3(0, 0, 0)) / len(g.data.vertices); n = n if n.dot(c - V3(0, 0, .9)) > 0 else -n
    P = [g.matrix_world @ v.co for v in g.data.vertices]; assert len(P) == 8, tag; P = P[4:]; L = []      # the outer face of the pane, in order
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % 4]; u, w = (a - p).normalized() * .028, (b - p).normalized() * .028; L += [p + u * (1 - math.sin(t)) + w * (1 - math.cos(t)) for t in (PI / 2 * j / 5 for j in range(6))]
    join('Gasket_Lip_' + tag, [swept(L, [(-.007, -.003), (-.006, .004), (-.002, .0065), (.004, .0072), (.010, .0072), (.010, -.003)], n, away=c)], BLACK)
for (s, t) in SD:
    # ---- mirrors: moulded shells on a bent tube
    yb = 1.955; S_ = []
    for x, z, w, h, r in ((1.285, 1.58, .165, .27, .036), (1.30, 1.345, .20, .155, .032)):
        ring_ = lambda d, y: [V3(s * (x + p.x), y, z + p.y) for p in rect((-w / 2 + d, w / 2 - d), (-h / 2 + d, h / 2 - d), max(r - d * .6, .010), 7)]
        S_.append(loft([ring_(d, y) for d, y in ((.0165, 1.916), (.0160, 1.9085), (.012, 1.9065), (.003, 1.9075), (.0, 1.912), (.0, 1.930), (.0008, 1.9305), (.0008, 1.932), (.0, 1.9325), (.001, 1.950), (.004, 1.965), (.010, 1.977), (.020, 1.986), (.036, 1.9915))], (False, True)))
    join('Mirror_Shells_' + t, S_, BLACK, 'Mirror_Main_' + t, 'Mirror_Low_' + t)
    X0 = .975; T_ = fillet([V3(s * X0, 1.93, 1.440), V3(s * X0, 1.934, 1.700), V3(s * 1.262, 2.004, 1.700), V3(s * 1.262, 2.004, 1.475), V3(s * 1.300, 1.985, 1.445), V3(s * 1.300, 1.968, 1.405)], .030, 7)
    clamp = [slab((s * 1.262, 1.985, 1.58), (0, 1, 0), (0, 0, 1), (-.034, .034), (-.036, .036), (0, .010), .006, .002), turned([(.013, -.034), (.0165, -.032), (.0165, .032), (.013, .034)], (s * 1.262, 2.004, 1.58), (0, 0, 1), 16)]
    join('Mirror_Tube_' + t, [rope(T_, .0105, 14), rope([V3(s * X0, 1.934, 1.462), V3(s * 1.290, 1.988, 1.458)], .0095, 12)] + clamp, BLACK, 'Mirror_Frame_' + t, 'Mirror_Bar_' + t)
    join('Mirror_Post_Fine_' + t, [turned([(.018, -.085), (.018, -.062), (.0225, -.060), (.0225, .060), (.0245, .062), (.0245, .078), (.0150, .083)], (s * X0, 1.93, 1.365), (0, 0, 1), 20)], BLACK, 'Mirror_Post_' + t)
    join('Mirror_Post_Bracket_' + t, [slab((s * (X0 - .018), 1.93, 1.355), (-s, 0, 0), (0, 0, 1), (-.026, .026), (-.055, .050), (0, .020), .004), *[turned([(.0265, -.008), (.0265, .008)], (s * X0, 1.93, z), (0, 0, 1), 20) for z in (1.325, 1.385)]] + [q for z in (1.320, 1.390) for q in hexed((s * (X0 - .038), 1.93, z), (-s, 0, 0), .006, .005)], GREEN)
    # ---- headlamp: rubber housing, chrome ring, bowl and bulb behind a fluted glass
    c = V3(s * .80, 2.535, .985); N = 48; ang = [2 * PI * i / N for i in range(N)]
    def sq(d, y, r=.03):      # outline of the housing seen under equal angles, so that it can be joined to the round opening
        h = .0925 - d; L = []
        for a in ang:
            u, w = math.cos(a), math.sin(a); k = h / max(abs(u), abs(w)); q = max(r - d, .004)
            if abs(u * k) > h - q and abs(w * k) > h - q: m = h - q; pu = (abs(u) + abs(w)) * m; k = pu + math.sqrt(max(pu * pu - 2 * m * m + q * q, 0))
            L.append(V3(c.x + u * k, y, c.z + w * k))
        return L
    ci = lambda r, y: [V3(c.x + r * math.cos(a), y, c.z + r * math.sin(a)) for a in ang]
    join('Headlight_Housing_Fine_' + t, [loft([sq(0, 2.480), sq(0, 2.574), sq(.002, 2.581), sq(.006, 2.5865), sq(.012, 2.589), ci(.0800, 2.590), ci(.0785, 2.588), ci(.0775, 2.570)], (True, False))], BLACK, 'Headlight_Housing_' + t)
    join('Headlight_Ring_' + t, [turned([(.0775, 0), (.0775, .010), (.0755, .0125), (.0725, .0125), (.0705, .010), (.0705, 0)], (c.x, 2.584, c.z), (0, 1, 0), 48)], STEEL, 'Headlight_Bezel_' + t)
    v = []; f = []; R8 = [(.0705, .0), (.066, -.012), (.056, -.026), (.042, -.037), (.026, -.044), (.010, -.047)]
    for r, h in R8: v += [V3(c.x + r * math.cos(a), 2.588 + h, c.z + r * math.sin(a)) for a in ang]
    f = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(len(R8) - 1) for i in range(N)] + [tuple(range((len(R8) - 1) * N, len(R8) * N))]
    if (v[0] - v[N]).cross(v[1] - v[0]).y < 0 and False: f = [q[::-1] for q in f]
    o = join('Headlight_Bowl_' + t, [(v, f)], LAMP, 'Headlight_Lens_' + t, open_=True); o.data.update()
    if o.data.polygons[-1].normal.y < 0: o.data.flip_normals()
    join('Headlight_Bulb_' + t, [turned([(.012, -.045), (.012, -.026), (.010, -.020), (.004, -.018)], (c.x, 2.588, c.z), (0, 1, 0), 16)], STEEL)
    # the glass: smooth dome with upright flutes, never in front of the coarse lens, or it would cover the lit one
    cols, rows = 60, 6; v = []; f = []
    for i in range(cols + 1):
        x = -.0703 + .1406 * i / cols; zz = math.sqrt(max(.0703 ** 2 - x * x, 0))
        for j in range(rows + 1): z = zz * (2 * j / rows - 1); r = math.hypot(x, z) / .0703; v.append(V3(c.x + x, 2.590 + .0165 * (1 - r ** 2.4) - (.0016 * (i % 4 in (0,)) if r < .93 and abs(z) < .055 else 0), c.z + z))
    f = [(i * (rows + 1) + j, (i + 1) * (rows + 1) + j, (i + 1) * (rows + 1) + j + 1, i * (rows + 1) + j + 1) for i in range(cols) for j in range(rows)]
    o = join('Headlight_Glass_' + t, [(v, f)], CLEAR, open_=True); o.data.update()
    if sum(p.normal.y for p in o.data.polygons) < 0: o.data.flip_normals()
    smooth(o, 60)
    A_ = fillet([V3(s * .692, 2.690, 1.078), V3(s * .770, 2.700, 1.078), V3(s * .885, 2.545, 1.150), V3(s * .885, 2.470, 1.150)], .032, 7)
    join('Headlight_Guard_Fine_' + t, [rope(A_, .0085, 12), turned([(.017, -.001), (.017, .003), (.010, .004)], (s * .697, 2.690, 1.078), (s, 0, 0), 16)], GREEN, 'Headlight_Guard_' + t)
    # ---- parking lamp and indicator: flange with screws, fluted lenses
    fl = [slab((s * .885, 2.092, .59), (0, 1, 0), (0, 0, 1), (-.086, .086), (-.064, .064), (0, .014), .018, .002, 5), slab((s * .885, 2.092, .59), (0, 1, 0), (0, 0, 1), (-.068, .068), (-.048, .048), (.010, .0605), .006, .003, 4)]
    fl += [screw((s * .885 + x, 2.106, .59 + z), (0, 1, 0), .0055) for x, z in ((-.035, .056), (.035, .056), (-.035, -.056), (.035, -.056), (-.077, 0), (.077, 0))]
    join('Lamp_Housing_Fine_' + t, fl, BLACK, 'Lamp_Housing_' + t)
    def lens(c, out, up, w, h, top, n, across=False):
        """moulded lens: raised pane with n flutes; top: height of its face"""
        u, up, out = frame(out, up); c = V3(*c); a, b = (up, u) if not across else (u, up); ha, hb = (h, w) if not across else (w, h); L = []
        for i in range(2 * n + 1): z = -ha + .003 + (2 * ha - .006) * i / (2 * n); L.append((z, top - (.0009 if i % 2 else 0)))
        pr = [(-ha, -.004), (-ha, top - .0025)] + L + [(ha, top - .0025), (ha, -.004)]; k = len(pr); v = [c + a * z + b * x + out * (y if abs(x) < hb - .002 else min(y, top - .0025)) for x in (-hb, -hb + .003, hb - .003, hb) for z, y in pr]
        return v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(3) for j in range(k - 1)] + [tuple(range(k)), tuple(range(3 * k, 4 * k))]
    join('Lamp_Turn_Fine_' + t, [lens((s * .916, 2.150, .59), (0, 1, 0), (0, 0, 1), .029, .041, .0088, 13)], ORANGE, 'Lamp_Turn_' + t); join('Lamp_Park_Fine_' + t, [lens((s * .854, 2.150, .59), (0, 1, 0), (0, 0, 1), .029, .041, .0088, 13)], LAMP, 'Lamp_Park_' + t)
    o = OLD['Side_Turn_' + t]; M3 = o.matrix_world.to_3x3(); d = M3 @ V3(s, 0, 0); q = o.matrix_world.translation
    join('Side_Turn_Base_' + t, [slab(q - d * .012, d, (0, 0, 1), (-.062, .062), (-.028, .028), (0, .015), .012, .002, 4)], BLACK); join('Side_Turn_Fine_' + t, [lens(q, d, (0, 0, 1), .054, .0215, .0148, 14, True)], ORANGE, 'Side_Turn_' + t)
    # ---- marker lamp: white face in a rubber ball
    c = V3(s * 1.11, 1.970, 1.345); join('Marker_Ball_Fine_' + t, [turned([(.018, -.052), (.022, -.050), (.022, -.034), (.016, -.030)], c, (0, 0, 1), 18), turned([(.004, -.034), (.018, -.029), (.029, -.017), (.034, -.002), (.034, .006), (.031, .011), (.0275, .012), (.0270, .009)], c, (0, 1, 0), 24), slab(c + V3(0, -.004, .030), (0, 1, 0), (0, 0, 1), (-.010, .010), (0, .018), (0, .006), .006)], BLACK, 'Marker_Stem_' + t)
    join('Marker_Face_' + t, [turned([(.0272, .008), (.0265, .0125), (.021, .0175), (.012, .0205), (.003, .0213)], c, (0, 1, 0), 24)], WHITE, 'Marker_Ball_' + t)

    # ---- doors: forged hinges, quadrant plate with its lever
    for nm, z in (('Low', .62), ('Top', 1.30)):
        d = out_side(s, z); hx_ = lambda y, z_, h=0: on_side(s, y, z_, h); pin = V3(s * ((uxz(z) if z > BELT else sx(z)) + .036), .69, z)
        join('Door_Hinge_Fine_%s_%s' % (nm, t), [slab(hx_(.735, z, -.002), d, (0, 0, 1), (-.026, .026), (-.046, .046), (0, .012), .006, .003)] + [q for h in (-.0305, .0305) for q in (turned([(.0135, h - .0135), (.0150, h - .012), (.0150, h + .012), (.0135, h + .0135)], pin, (0, 0, 1), 20), slab(pin + V3(0, .022, h), (s, 0, 0), (0, 0, 1), (-.024, .024), (-.0125, .0125), (-.024, .010), .003))] + [q for h in (-.030, .030) for q in hexed(hx_(.748, z + h, .010), d, .0065, .006)], GREEN, 'Door_Hinge_%s_%s' % (nm, t))
        join('Door_HingePin_Fine_%s_%s' % (nm, t), [turned([(.006, -.058), (.0085, -.056), (.0085, .048), (.0125, .0485), (.0125, .054), (.009, .058)], pin, (0, 0, 1), 16)], DARK, 'Door_HingePin_%s_%s' % (nm, t))
        # leaf on the door: knuckle, tapering arm, eye plate with two screws
        lo = -.068 if nm == 'Top' else -.052; pl = [(.600, z + .016), (.600, z - .016), (.585, z + lo + .018), (.570, z + lo), (.548, z + lo - .004), (.532, z + lo + .012), (.530, z + .004), (.540, z + .017), (.560, z + .022)]; h0 = .013
        arm = [[pin + V3(s * e, -y, w) for e, w in ((-.007, -.014), (.007, -.014), (.007, .014), (-.007, .014))] for y in (.006,)] + [[hx_(y, z + w, h) for h, w in ((h0 - .003, -wd), (h1, -wd), (h1, wd), (h0 - .003, wd))] for y, wd, h1 in ((.655, .012, .036), (.620, .010, .030), (.585, .008, .025), (.548, .005, .0175))]
        join('Door_HingeArm_Fine_%s_%s' % (nm, t), [turned([(.0135, -.0155), (.0150, -.014), (.0150, .014), (.0135, .0155)], pin, (0, 0, 1), 20), loft(arm), loft([[hx_(.565 + (y - .565) * k, z + lo / 2 + (zz - z - lo / 2) * k, h) for y, zz in pl] for k, h in ((1, .008), (1, .0165), (.95, .0185))])] + [q for y, zz in ((.553, z + .006), (.556, z + lo + .010)) for q in [turned([(.011, .018), (.011, .021), (.006, .0245)], hx_(y, zz, 0), d, 14)]], GREEN, 'Door_HingeArm_%s_%s' % (nm, t))
    d = out_side(s, .95); pt = lambda y, z, h=0: on_side(s, y, z, h)
    arc = [(.068 + .215 * math.sin(a), .888 + .222 * math.cos(a)) for a in (math.radians(2 + 76 * i / 12) for i in range(13))]; Q = [(.066, 1.108)] + arc[1:] + [(.279, .905), (.279, .846), (-.027, .846), (-.027, .925), (.010, .925)]
    cy_, cz_ = .13, .95; ins = lambda k: [(cy_ + (y - cy_) * k, cz_ + (z - cz_) * k) for y, z in Q]
    join('Door_Handle_Panel_Fine_' + t, [loft([[pt(y, z, h) for y, z in ins(k)] for k, h in ((1, .010), (1, .0138), (.992, .0150))])], GREEN, 'Door_Handle_Panel_' + t)
    join('Door_Handle_Groove_' + t, [swept([pt(y, z, .012) for y, z in Q], [(-.001, 0), (.0035, 0), (.0035, .0007), (-.001, .0007)], d, away=pt(cy_, cz_, .012))], BLACK, 'Door_Handle_Panel_' + t)
    join('Door_Handle_Screws_' + t, [screw(pt(y, z, .015), d, .006) for y, z in ((.082, 1.085), (.215, 1.020), (.262, .880), (.262, .862), (-.012, .914), (-.012, .857), (.045, .914))], GREEN, 'Door_Handle_Panel_' + t)
    H = [turned([(.030, 0), (.030, .004), (.024, .006), (.024, .020), (.021, .024), (.021, .044), (.018, .047), (.008, .047)], pt(.010, .885, .014), d, 24)]
    a, b = pt(.010, .885, .046), pt(.216, .965, .040); ax = (b - a).normalized(); up_ = ax.cross(d).normalized(); bar = []
    for k, w, e in ((-.02, .010, .006), (.04, .014, .0085), (.20, .0125, .0085), (.30, .0145, .0095), (.60, .0160, .0100), (.88, .0145, .0095), (.97, .012, .0075), (1.02, .006, .004)): m = a.lerp(b, k); bar.append([m + up_ * (w * math.cos(q)) + d * (e * math.sin(q)) for q in (2 * PI * i / 14 for i in range(14))])
    H += [loft(bar), slab(pt(.243, .872, .015), d, (0, 0, 1), (-.013, .013), (-.004, .004), (0, .022), .003)]; join('Door_Handle_Fine_' + t, H, BLACK, 'Door_Handle_' + t, 'Door_Handle_Hub_' + t)

    # ---- wheel arches: moulded rubber with a bead, brushes of single bristles
    for nm, arch, w, rad in (('Front', [(1.215, 1.12)] + FA[1:], .085, .035), ('Rear', RA, .05, .045)):
        P = [on_side(s, p.y, p.z) for p in fillet([V3(0, y, z) for y, z in arch], rad, 6)]; y0 = AXLE if nm == 'Front' else -AXLE
        pr = [(-.007, -.012), (-.007, .044), (-.003, .052), (.005, .0565), (.013, .055), (.018, .049), (.024, .046), (w * .60, .030), (w - .010, .013), (w - .002, .010), (w, .004), (w, -.012)]
        join('Arch_%s_Fine_%s' % (nm, t), [swept(P, pr, V3(s, 0, -.07), False, away=V3(s * 1.25, y0, .5))], BLACK, 'Arch_%s_%s' % (nm, t))
    rn = random.Random(7)
    for n_ in ('Arch_Brush_' + t, 'Arch_Brush2_' + t):
        o = OLD[n_]; ys = [v.co.y for v in o.data.vertices]; L_ = max(ys) - min(ys); B = [slab(at(o, (0, 0, .030)), o.matrix_world.to_3x3() @ V3(s, 0, 0), o.matrix_world.to_3x3() @ V3(0, 0, 1), (-L_ / 2, L_ / 2), (-.012, .016), (-.012, .017), .002, .002, 2)]
        for i in range(int(L_ / .0028)):      # the wall behind stands up to 10 mm outside the middle of the brush: both rows hang in front of it
            y = -L_ / 2 + .003 + i * .0028; x = (.0125, .0155)[i % 2] * s; e = V3(s * rn.uniform(-.001, .004), rn.uniform(-.005, .005), -.046 - rn.uniform(0, .010)); r = .0022
            B.append(([at(o, (x + r * math.cos(q), y + r * math.sin(q), .022)) for q in (0, 2.1, 4.2)] + [at(o, (x + e.x + r * .5 * math.cos(q), y + e.y + r * .5 * math.sin(q), e.z)) for q in (0, 2.1, 4.2)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5)]))
        join(n_[:-2] + '_Fine_' + t, B, BLACK, n_)
    o = OLD['Mudflap_' + t]; join('Mudflap_Rail_' + t, [slab(at(o, (0, e * .0075, .145)), o.matrix_world.to_3x3() @ V3(0, e, 0), (0, 0, 1), (-.17, .17), (-.014, .014), (0, .004), .003) for e in (-1, 1)] + [q for x in (-.14, -.05, .05, .14) for q in hexed(at(o, (x, -.0115, .145)), o.matrix_world.to_3x3() @ V3(0, -1, 0), .007, .006)], DARK)

    # ---- towing lug, shackle, lifting eyes
    LG = V3(s * .457, 2.655, .68); prf = [V3(0, 2.655 + .050 * math.cos(a), .68 + .050 * math.sin(a)) for a in (math.radians(-90 + 180 * i / 14) for i in range(15))] + [V3(0, 2.515, .730), V3(0, 2.515, .630)]
    join('Tow_Lug_Fine_' + t, [loft([[V3(LG.x + x, LG.y + (p.y - LG.y) * k, LG.z + (p.z - LG.z) * k) for p in prf] for x, k in ((-.0225, .93), (-.0195, 1), (.0195, 1), (.0225, .93))])], DARK, 'Tow_Lug_' + t)
    U = [V3(LG.x - .045, 2.655, .682)] + [V3(LG.x - .045 * math.cos(a), 2.665, .56 - .045 * math.sin(a)) for a in (PI * i / 16 for i in range(17))] + [V3(LG.x + .045, 2.655, .682)]
    join('Shackle_Fine_' + t, [rope(fine_path(U, .03), .014, 16)] + [turned([(.014, -.012), (.022, -.0125), (.0245, -.010), (.0245, .010), (.022, .0125), (.014, .012)], LG + V3(e * .045, 0, .004), (1, 0, 0), 22) for e in (-1, 1)], GREEN, 'Shackle_' + t)
    join('Shackle_Pin_Fine_' + t, [turned([(.010, -.076), (.012, -.074), (.012, .058)], LG, (1, 0, 0), 18), turned([(.018, -.072), (.019, -.071), (.019, -.061), (.018, -.060)], LG, (1, 0, 0), 6), turned([(.0165, .058), (.0175, .0595), (.0175, .069), (.0165, .070)], LG, (1, 0, 0), 20)], DARK, 'Shackle_Pin_' + t)
    c = V3(s * .72, 1.915, 1.390); RG = [c + V3(.043 * math.cos(a), 0, .050 * math.sin(a)) for a in (2 * PI * i / 32 for i in range(32))]; r_ = [.0150 + .0065 * max(0, -math.sin(2 * PI * i / 32)) ** 2 for i in range(32)]; v = []
    for i, p in enumerate(RG): m = (p - c).normalized(); v += [p + m * (r_[i] * math.cos(q)) + V3(0, 1, 0) * (r_[i] * math.sin(q)) for q in (2 * PI * j / 14 for j in range(14))]
    foot = [[V3(s * .72 + p.x, 1.915 + p.y, z) for p in rect((-w, w), (-h, h), r, 5)] for w, h, r, z in ((.077, .0385, .010, 1.296), (.077, .0385, .010, 1.324), (.0745, .036, .009, 1.327), (.050, .0275, .012, 1.329), (.046, .0245, .012, 1.338), (.040, .0205, .011, 1.352))]
    join('Lift_Eye_Fine_' + t, [(v, [(i * 14 + j, (i + 1) % 32 * 14 + j, (i + 1) % 32 * 14 + (j + 1) % 14, i * 14 + (j + 1) % 14) for i in range(32) for j in range(14)]), loft(foot)] + [q for x in (-1, 1) for y in (-1, 1) for q in hexed((s * .72 + x * .062, 1.915 + y * .024, 1.327), (0, 0, 1), .0085, .009)], GREEN, 'Lift_Eye_' + t, 'Lift_Foot_' + t, 'Lift_Foot2_' + t)
    # rear eye: one plate with a round head, five screws
    n_ = V3(s * .91, 0, .41).normalized(); ey, ez = -2.490, 1.592; O_ = []; I_ = []; NN = 40; hw = .067; foot_ = -.200
    for i in range(NN):
        a = 2 * PI * i / NN; u, w = math.cos(a), math.sin(a); k = hw if w >= 0 else min(hw / max(abs(u), 1e-6), foot_ / w); O_.append((u * k, w * k)); I_.append((u * .036, w * .036))
    pp = lambda y, zz, h: on_side(s, ey + y, ez, h) + V3(-s * .41, 0, .91).normalized() * zz
    ld = [loft([[pp(y * k, z * k, h) for y, z in O_] for k, h in ((1, -.004), (1, .040), (.965, .0435))] + [[pp(y * k, z * k, h) for y, z in I_] for k, h in ((1.08, .0435), (1, .040), (1, -.004), (1.0, -.0041))], (False, False))]
    ld += [loft([[pp(y, z, -.0041) for y, z in I_], [pp(y, z, -.004) for y, z in O_]], (False, False))] + [turned([(.0165, .043), (.0165, .046), (.0155, .0475), (.006, .0475)], pp(y, z, 0), n_, 18) for y, z in ((-.043, -.070), (.043, -.070), (0, -.118), (-.043, -.168), (.043, -.168))]
    join('Lift_Plate_Rear_Fine_' + t, ld, GREEN, 'Lift_Plate_Rear_' + t, 'Lift_Eye_Rear_' + t, *['Bolt_LiftR_%s%d' % (t, i) for i in range(5)])

    # ---- rear lamps, reflector, smoke dischargers
    fr = [slab((s * 1.03, -2.736, 1.355), (0, -1, 0), (0, 0, 1), (-.127, .127), (-.060, .060), (0, .012), .008, .002, 4)] + [swept([V3(s * 1.03 + p.x, -2.748, 1.355 + p.y) for p in rect((-.119, .119), (-.053, .053), .006, 4)], [(-.003, -.001), (-.002, .004), (.002, .004), (.003, -.001)], (0, -1, 0))]
    join('Rear_Lamp_Fine_' + t, fr + [screw((s * 1.03 + x, -2.749, 1.355 + z), (0, -1, 0), .004) for x in (-.111, .111) for z in (-.045, .045)], BLACK, 'Rear_Lamp_' + t)
    for i, (m_, w_) in enumerate(((ORANGE, .06), (RED, .07), (LAMP, .05))): join('Rear_Lens_Fine_%s_%d' % (t, i), [lens((s * (1.115 - .075 * i), -2.749, 1.355), (0, -1, 0), (0, 0, 1), w_ / 2, .0475, .0118, 15)], m_, 'Rear_Lens_%s_%d' % (t, i))
    o = OLD['Rear_Reflector_' + t]; c = o.matrix_world.translation; join('Rear_Reflector_Rim_' + t, [turned([(.049, -.012), (.049, .009), (.0465, .0125), (.0425, .0125), (.0415, .009)], c, (0, -1, 0), 32)], BLACK); join('Rear_Reflector_Fine_' + t, [turned([(.0418, .004), (.0418, .0095), (.030, .0108), (.012, .0112)], c, (0, -1, 0), 32)], RED, 'Rear_Reflector_' + t)
    for i in range(1, 4):
        o = OLD['Smoke_%s_%d' % (t, i)]; Z = o.matrix_world.to_3x3() @ V3(0, 0, 1); q = o.matrix_world.translation
        join('Smoke_Fine_%s_%d' % (t, i), [turned([(.034, -.156), (.046, -.156), (.0495, -.152), (.0505, -.140), (.0505, -.094), (.052, -.092), (.0545, -.088), (.0545, -.030), (.052, -.026), (.0505, -.024), (.0505, .040), (.0520, .041), (.0520, .050), (.0505, .051), (.0505, .105)], q, Z, 32), turned([(.010, -.172), (.013, -.171), (.013, -.156)], q, Z, 14)] + [slab(q + Z * -.059 + o.matrix_world.to_3x3() @ V3(0, e * .052, 0), o.matrix_world.to_3x3() @ V3(0, e, 0), Z, (-.012, .012), (-.022, .022), (0, .012), .003) for e in (-1, 1)], GREEN, o.name)
        join('Smoke_Cap_Fine_%s_%d' % (t, i), [turned([(.0535, .098), (.0565, .099), (.0575, .103), (.0565, .107), (.0565, .138), (.0545, .1455), (.050, .150), (.030, .1535), (.010, .1545)], q, Z, 32), slab(q + Z * .150, Z, o.matrix_world.to_3x3() @ V3(0, 1, 0), (-.009, .009), (-.026, .026), (0, .0095), .007)], DARK, 'Smoke_Cap_%s_%d' % (t, i))

    # ---- aerials
    f_ = OLD['Antenna_Foot_' + t]; c = f_.matrix_world.translation; zb = c.z - .035
    join('Antenna_Foot_Fine_' + t, [loft([[c + V3(p.x, p.y, h) for p in rect((-w, w), (-w, w), .012, 4)] for w, h in ((.060, -.036), (.060, -.018), (.057, -.015), (.040, -.013), (.036, .030), (.032, .035))])] + [q for x in (-1, 1) for y in (-1, 1) for q in hexed(c + V3(x * .046, y * .046, -.015), (0, 0, 1), .007, .007)], GREEN, f_.name)
    pr = [(.031, -.001), (.031, .006)] + [q for i in range(10) for q in ((.0285 - .0006 * i, .009 + .0135 * i), (.0325 - .0009 * i, .0125 + .0135 * i), (.0325 - .0009 * i, .0185 + .0135 * i), (.0285 - .0006 * i, .0215 + .0135 * i))] + [(.018, .150), (.012, .160)]
    join('Antenna_Spring_Fine_' + t, [turned(pr, (c.x, c.y, zb + .07), (0, 0, 1), 20)], BLACK, 'Antenna_Spring_' + t)

# ---- winch: guide plate with a rolled mouth, stranded rope around the pin of the coupling
FD = V3(0, 1, 0); wc = V3(wx0, 2.77, .805)
join('Winch_Plate', [slab((wx0 - .012, 2.690, .785), FD, (0, 0, 1), (-.1075, .1075), (-.0925, .0925), (-.010, .080), .014, .004, 5), turned([(.082, -.004), (.082, .004), (.0795, .010), (.0790, .030), (.0770, .041), (.0720, .048), (.0650, .0505), (.0570, .048), (.0510, .042), (.0450, .030), (.0415, .012), (.0400, -.010)], wc, FD, 48)] + [q for x, z in ((-.105, .075), (.080, .080), (-.105, -.075), (.080, -.080), (-.105, 0)) for q in hexed((wx0 + x * .88 - .002, 2.7695, .785 + z), FD, .0075, .007)], GREEN, 'Winch_Housing', 'Winch_Housing_Tube')
PN = V3(-.02, 2.77, .675); cab = fillet([V3(wx0, 2.750, .805), V3(wx0 - .01, 2.845, .797), V3(wx0 - .075, 2.868, .722), V3(wx0 - .150, 2.830, .682)], .035, 7)
join('Winch_Cable_Fine', [rope(fine_path(cab, .005), .0095, 18, lay=48)] + [rope(fine_path([V3(wx0 - .135, 2.838, .686 + e * .006)] + [PN + V3(.030 * math.cos(a), .030 * math.sin(a), e * .004) for a in (math.radians(e * (62 + 14 * i)) for i in range(10))] , .005), .0070, 18, lay=60) for e in (1,)] + [rope(fine_path([V3(wx0 - .135, 2.834, .680), PN + V3(.055, .020, -.004), PN + V3(.012, -.030, -.002)], .005), .0070, 18, lay=60)], STEEL, 'Winch_Cable')
a, b = V3(wx0 - .080, 2.866, .718), V3(wx0 - .138, 2.838, .686); join('Winch_Ferrule_Fine', [turned([(.0095, 0), (.0135, .002), (.0145, .005), (.0145, .062), (.0135, .066), (.0095, .068)], a, (b - a).normalized(), 20)], STEEL, 'Winch_Ferrule')
jaw = lambda k: [PN + V3(p.x * k, p.y * k, 0) for p in [V3(.050 * math.cos(q), .050 * math.sin(q), 0) for q in (PI * i / 14 for i in range(15))] + [V3(-.056, -.066, 0), V3(.056, -.066, 0)]]
join('Coupling_Jaw_Fine', [loft([[p + V3(0, 0, z + h) for p in jaw(k)] for h, k in ((-.0125, .90), (-.009, 1), (.009, 1), (.0125, .90))]) for z in (-.045, .025)], GREEN, 'Coupling_Jaw_63', 'Coupling_Jaw_70')
join('Coupling_Block_Fine', [slab((-.02, 2.600, .665), FD, (0, 0, 1), (-.075, .075), (-.065, .065), (0, .098), .012, .004, 4)] + [q for x in (-1, 1) for z in (-1, 1) for q in hexed((-.02 + x * .058, 2.6975, .665 + z * .046), FD, .0105, .010)], GREEN, 'Coupling_Block')
join('Coupling_Pin_Fine', [turned([(.011, -.078), (.014, -.075), (.014, .062), (.019, .063), (.019, .070), (.012, .073)], PN, (0, 0, 1), 18), rope(fillet([PN + V3(0, 0, .066), PN + V3(0, 0, .088), PN + V3(-.030, .030, .088)], .012, 5), .009, 12)], DARK, 'Coupling_Pin')
join('Coupling_Lever_Fine', [turned([(.0125, 0), (.0125, .040), (.0105, .042), (.0105, .085), (.0160, .087), (.0175, .092), (.0175, .106), (.0150, .111), (.006, .112)], (-.09, 2.66, .66), (-1, 0, 0), 18)], GREEN, 'Coupling_Lever', 'Coupling_Knob')
def links(pts, pitch=.024, w=.0075, r=.0026, n=5):
    """round links along a line, every second one turned"""
    P = fine_path(pts, .002); q = max(2, round(len(P) * .002 / pitch)); out = []
    for k in range(q):
        a, b = P[int(k * (len(P) - 1) / q)], P[int((k + 1) * (len(P) - 1) / q)]; d = (b - a).normalized(); u = d.cross(V3(0, 1, 0)); u = (u if u.length > .2 else d.cross(V3(1, 0, 0))).normalized(); t_ = d.cross(u); u = t_ if k % 2 else u; c = (a + b) / 2; e = (b - a).length / 2 + r - w * .9
        out.append(rope([c + d * (e * (1 if j < 6 else -1) + w * math.sin(g)) * 1 + u * (w * math.cos(g)) for j in range(12) for g in [PI * (j / 5 if j < 6 else 1 + (j - 6) / 5)]], r, n, closed=True))
    return out
for s, t in SD: join('Chain_Shackle_Fine_' + t, links(fillet([V3(s * .457 - .077, 2.655, .682), V3(s * .457 - .079, 2.660, .545), V3(s * .457 - .035, 2.668, .470), V3(s * .457 + .045, 2.668, .478), V3(s * .457 + .079, 2.660, .550), V3(s * .457 + .077, 2.655, .682)], .03)), STEEL, 'Chain_Shackle_' + t)
join('Chain_Coupling_Fine', links(fillet([V3(-.024, 2.772, .757), V3(-.052, 2.812, .752), V3(-.056, 2.824, .70), V3(-.056, 2.822, .545), V3(-.040, 2.800, .492), V3(-.022, 2.775, .520), V3(-.020, 2.770, .592)], .018)), STEEL, 'Chain_Coupling')
P = [V3(*q) for q in [(-.190 + .034 * math.sin(a * PI / 24) * (1 - math.cos(a * PI / 24)) * .75, 2.672 + .012 * math.sin(a * PI / 24), .555 + .105 * math.cos(a * PI / 24)) for a in range(48)]]; join('Wire_Loop_Fine', [rope(P, .0017, 6, closed=True)], STEEL, 'Wire_Loop')

# ---- wipers: cast arm on its pivot, blade with rubber
def wiper2(tag, quad, pu, b0, b1, side=1):
    p = [V3(*q) for q in quad]; n = (p[1] - p[0]).cross(p[3] - p[0]).normalized(); n = n if n.dot((p[0] + p[2]) / 2 - V3(0, 0, .9)) > 0 else -n; mir = lambda q: V3(q.x * side, q.y, q.z)
    w = lambda u, v, h: mir((p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[3] * (1 - u) + p[2] * u) * v + n * h); N_ = mir(n); um = (b0 + b1) / 2; a0, a1, a2 = w(pu, .13, .040), w(pu * .55 + um * .45, .195, .038), w(um, .250, .028)
    B = [turned([(.016, -.030), (.016, -.012), (.0185, -.011), (.0185, .002), (.0165, .006), (.010, .008), (.0075, .0125), (.003, .0125)], a0, N_, 20)]; L = []
    for q, wd, h in ((a0 - (a1 - a0).normalized() * .012, .009, .004), (a0.lerp(a1, .12), .0135, .0075), (a0.lerp(a1, .45), .0125, .0085), (a0.lerp(a1, .52), .0105, .0070), (a1, .0085, .0060), (a1.lerp(a2, .6), .0060, .0035), (a2 + N_ * .006, .0048, .0025)): d = (a2 - a0).normalized().cross(N_).normalized(); L.append([q + d * (wd * math.cos(g)) + N_ * (h * math.sin(g)) for g in (2 * PI * i / 10 for i in range(10))])
    B.append(loft(L)); e0, e1 = w(b0, .265, .012), w(b1, .235, .012); d = (e1 - e0).normalized(); u = d.cross(N_).normalized()
    B.append(loft([[e0.lerp(e1, k) + u * x + N_ * h for x, h in ((-.0012, -.0065), (.0012, -.0065), (.0014, -.001), (.0040, .0005), (.0040, .0045), (-.0040, .0045), (-.0040, .0005), (-.0014, -.001))] for k in (0, 1)]))
    for k0, k1, h in ((.04, .46, .0095), (.54, .96, .0095), (.24, .76, .0160)): B.append(loft([[e0.lerp(e1, k0 + (k1 - k0) * i / 6) + u * x + N_ * (.0045 + (h - .0045) * math.sin(PI * i / 6) ** .6 + q) for x, q in ((-.0032, 0), (.0032, 0), (.0024, .0028), (-.0024, .0028))] for i in range(7)]))
    B.append(slab(e0.lerp(e1, .5) + N_ * .013, N_, d, (-.0065, .0065), (-.018, .018), (0, .009), .002)); join('Wiper_Fine_' + tag, B, BLACK, 'Wiper_Pivot_' + tag, 'Wiper_Arm_' + tag, 'Wiper_Blade_' + tag)
for i, (a, b0, b1) in enumerate(((.37, .09, .31), (.62, .35, .57), (.87, .61, .83))): wiper2('F%d' % i, [WINDOWS['Windscreen'][0][k] for k in (1, 0, 3, 2)], a, b0, b1)
for s, t in SD: wiper2('S' + t, WINDOWS['Side' + t][0], .72, .30, .60, s)

# ---- hatches: spring capsules with their end caps, round grips; the gunner's belong to the weapon station
for tag, x, y, r1, z in (('Driver', 0, 1.00, .255, 1.742), ('Left', -.46, .08, .31, 1.735)):
    o = OLD['Hatch_Spring_' + tag]; Mx = o.matrix_world.to_3x3(); d = Mx @ V3(1, 0, 0); c = o.matrix_world.translation
    join('Hatch_Spring_Fine_' + tag, [turned([(.024, -.122), (.030, -.120), (.0325, -.116), (.0325, -.092), (.0305, -.090), (.0305, .090), (.0325, .092), (.0325, .116), (.030, .120), (.024, .122)], c, d, 28)] + [screw(c + d * (e * .1205) + (Mx @ V3(0, .019 * math.cos(q), .019 * math.sin(q))), d * e, .0042) for e in (-1, 1) for q in (PI / 4 + PI / 2 * i for i in range(4))], GREEN, o.name)
    q = (lambda p: _R @ p) if tag == 'Driver' else (lambda p: p); P = [q(p) for p in fillet([V3(x - .08, y + r1 * .45, z + .085), V3(x - .08, y + r1 * .45, z + .125), V3(x + .08, y + r1 * .45, z + .125), V3(x + .08, y + r1 * .45, z + .085)], .022, 6)]
    join('Hatch_Grip_Fine_' + tag, [rope(P, .008, 12)] + [turned([(.017, 0), (.017, .004), (.010, .008)], P[k] + V3(0, 0, .002), (0, 0, 1), 16) for k in (0, -1)], DARK, 'Hatch_Grip_' + tag)
for i, (x, y) in enumerate(((-.81, -1.08), (-.81, -1.95), (-.20, -2.05))):
    if 'Deck_Handle_%d' % i in OLD: join('Deck_Handle_Fine_%d' % i, [rope(fillet([V3(x, y - .09, zr(y) + .02), V3(x, y - .09, zr(y) + .075), V3(x, y + .09, zr(y) + .085), V3(x, y + .09, zr(y) + .02)], .022, 6), .009, 12)] + [turned([(.019, 0), (.019, .005), (.011, .010)], V3(x, y + e, zr(y + e) + .026), (0, 0, 1), 16) for e in (-.09, .09)], GREEN, 'Deck_Handle_%d' % i)
o = OLD['Rear_Hatch_Handle']; H = [rp(.40, 1.10, .015), rp(.40, 1.10, .055), rp(.40, .95, .055), rp(.40, .95, .015)]; join('Rear_Hatch_Handle_Fine', [rope(fillet(H, .022, 6), .010, 14)] + [turned([(.019, 0), (.019, .004), (.012, .008)], p, NR, 16) for p in (H[0], H[3])], BLACK, o.name)

# ---- stowage box: bin with a rim, ribbed lid, webbing over it
o = OLD['Stowage_Bin']; Mb = o.matrix_world; tier = lambda w, h, z, r: [Mb @ V3(p.x, p.y, z) for p in rect((-w, w), (-h, h), r, 4)]
join('Stowage_Bin_Fine', [loft([tier(w, h, z, r) for w, h, z, r in ((.228, .258, -.100, .030), (.236, .266, -.094, .032), (.250, .280, .060, .034), (.250, .280, .070, .034), (.262, .292, .072, .036), (.262, .292, .088, .036), (.250, .280, .090, .034))])] + [slab(Mb @ V3(x, e * .262, -.02), Mb.to_3x3() @ V3(0, e, 0), Mb.to_3x3() @ V3(0, 0, 1), (-.006, .006), (-.07, .085), (0, .014), .002) for x in (-.16, 0, .16) for e in (-1, 1)], BLACK, 'Stowage_Bin')
tl_ = [loft([tier(w, h, z, r) for w, h, z, r in ((.268, .298, .086, .038), (.276, .306, .090, .040), (.276, .306, .108, .040), (.270, .300, .116, .038), (.225, .250, .128, .036), (.200, .225, .131, .030))])] + [loft([[Mb @ V3(x + p.x, p.y, z) for p in rect((-w, w), (-h, h), .010, 3)] for w, h, z in ((.022, .205, .122), (.020, .200, .137), (.014, .192, .140))]) for x in (-.13, 0, .13)]
join('Stowage_Lid_Fine', tl_, BLACK, 'Stowage_Lid')
W = []; K = []
for y in (-.160, 0, .160):
    pth = fillet([V3(-.2580, y, -.095), V3(-.2830, y, .098), V3(-.245, y, .1285), V3(-.10, y, .1445), V3(.10, y, .1445), V3(.245, y, .1285), V3(.2830, y, .098), V3(.2580, y, -.095)], .018, 3); a, b = [], []
    n = len(pth); v = []
    for i, p in enumerate(pth): d = (pth[min(i + 1, n - 1)] - pth[max(i - 1, 0)]).normalized(); m = V3(-d.z, 0, d.x); m = m if m.dot(p - V3(0, y, 0)) > 0 else -m; v += [Mb @ (p + V3(0, e, 0) + m * h) for e, h in ((-.0135, 0), (.0135, 0), (.0135, .0022), (-.0135, .0022))]
    W.append((v, [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), tuple(range(4 * n - 4, 4 * n))])); K.append(slab(Mb @ V3(-.274, y, .02), Mb.to_3x3() @ V3(-1, 0, .13), Mb.to_3x3() @ V3(0, 0, 1), (-.019, .019), (-.014, .014), (.001, .008), .003))
join('Stowage_Strap_Fine', W, GREEN, *['Stowage_Strap_%d' % i for i in range(3)]); join('Stowage_Buckles', K, STEEL)

# ---- wheel, in the frame of one wheel, +X outwards; the four share the meshes
def share(kind, parts, m, angle=35):
    me = None
    for w in ('FR', 'FL', 'RR', 'RL'):
        old = OLD['%s_%s' % (kind, w)]
        if me is None: o = join('%s_Fine_%s' % (kind, w), parts, m); smooth(o, angle); me = o.data
        else: o = bpy.data.objects.new('%s_Fine_%s' % (kind, w), me); col.objects.link(o); o['fine'] = 1
        o.parent = old.parent; o.matrix_parent_inverse.identity(); old['coarse'] = 1
XD = (1, 0, 0); half = [(.268, .118), (.285, .140), (.303, .1510), (.320, .158), (.333, .1605), (.337, .1615), (.340, .1645), (.346, .1645), (.349, .1625), (.370, .1665), (.399, .1672), (.402, .1700), (.408, .1700), (.411, .1674), (.415, .1675), (.420, .1674), (.422, .1692), (.427, .1692), (.429, .1670), (.440, .1650), (.443, .1680), (.449, .1675), (.452, .1630), (.470, .1530), (.4795, .1440), (.4830, .1340), (.4860, .060)]
v, f = turned([(a, -b) for a, b in half if a in (.268, .320, .370, .415, .452, .470, .4795, .4830)] + [(a, b) for a, b in reversed(half)], (0, 0, 0), XD, 64); share('Tyre', [(v, f[:-2])], BLACK, 28)
ST = 2 * PI / 32; TB = []
def block(poly, tiers):
    """tread block: tiers of (radius, size)"""
    cx = sum(p[0] for p in poly) / len(poly); ca = sum(p[1] for p in poly) / len(poly); L = []
    for r, k in tiers: L.append([V3(cx + (x - cx) * k, r * math.cos((ca + (a - ca) * k) * ST), r * math.sin((ca + (a - ca) * k) * ST)) for x, a in poly])
    v, f = loft(L, (False, True)); TB.append((v, f))
for i in range(32):
    for sd in (1, -1):
        o_ = i + (0 if sd > 0 else .5); P = [(.006, .03), (.022, -.055), (.040, -.095), (.058, .02), (.073, .13), (.076, .30), (.076, .47), (.073, .61), (.056, .67), (.040, .71), (.022, .62), (.006, .50)]
        block([(sd * x, o_ + a) for x, a in P], ((.480, 1.05), (.488, .98), (.5075, .92), (.510, .885)))
        a0, a1 = o_ + .42, o_ + 1.06; L = []      # shoulder lug that wraps down the side wall, with its step
        for x, r, w in ((.081, .480, .0), (.0835, .5065, .02), (.0865, .5095, .045), (.118, .5090, .045), (.141, .5055, .045), (.1505, .4950, .05), (.1600, .4780, .06), (.1650, .4620, .09), (.1665, .4555, .12), (.1610, .4530, .13)): L.append((x, r, w))
        n = len(L); v = [V3(sd * x, r * math.cos((a + e * w) * ST), r * math.sin((a + e * w) * ST)) for a, e in ((a0 - .015, 0), (a0, 1), (a1, -1), (a1 + .015, 0)) for x, r, w in [(x - (.0022 if e == 0 else 0), r - (.0030 if e == 0 else 0), w) for x, r, w in L]]
        v[:n] = [p for p in [V3(sd * (x - .004), (r - .020 if j < 6 else r - .008) * math.cos((a0 - .03) * ST), (r - .020 if j < 6 else r - .008) * math.sin((a0 - .03) * ST)) for j, (x, r, w) in enumerate(L)]]; v[3 * n:] = [V3(sd * (x - .004), (r - .020 if j < 6 else r - .008) * math.cos((a1 + .03) * ST), (r - .020 if j < 6 else r - .008) * math.sin((a1 + .03) * ST)) for j, (x, r, w) in enumerate(L)]
        f = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(3) for j in range(n - 1)] + [(0, n, 2 * n, 3 * n), (n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1)]; TB.append((v, f))
share('Tread', TB, BLACK, 25)
rim = [(.250, -.135), (.277, -.135), (.277, -.110), (.240, -.090), (.240, .060), (.262, .094), (.2695, .102), (.2790, .128), (.2785, .1335), (.2745, .1405), (.2705, .1425), (.2640, .1405), (.2600, .1360), (.2560, .1250), (.2510, .1130), (.2440, .1040), (.2360, .1000), (.2290, .0990), (.2240, .1010), (.2215, .1060), (.2180, .1230), (.2160, .1280), (.2110, .1310), (.0820, .1310), (.0795, .1300), (.0790, .1265), (.0755, .1265), (.0750, .1330), (.0735, .1355), (.0700, .1370), (.0100, .1370)]
o = join('Rim_T', [turned(rim, (0, 0, 0), XD, 72)], GREEN); CU = join('Rim_C', [turned([(.0215, -.05), (.0215, .024), (.0235, .0265), (.0275, .0305), (.0275, .05)], (.1010, .156 * math.cos(a), .156 * math.sin(a)), XD, 20) for a in (2 * PI * (i + .5) / 10 for i in range(10))], DARK)
q = o.modifiers.new('b', 'BOOLEAN'); q.object = CU; q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); parts = [([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])]; O.remove(o); O.remove(CU); share('Rim', parts, GREEN, 30)
NU = []
for i in range(10):
    a = 2 * PI * (i + .5) / 10; c = V3(.100, .156 * math.cos(a), .156 * math.sin(a)); NU += [turned([(.0200, -.004), (.0200, .004), (.0185, .006), (.0140, .006)], c, XD, 20), turned([(.0162, .005), (.0162, .019), (.0148, .0225), (.0100, .0225)], c, XD, 6), turned([(.0085, .020), (.0085, .0345), (.0070, .0365), (.0030, .0365)], c, XD, 12)]
for i in range(14): a = 2 * PI * i / 14; NU.append(turned([(.0062, 0), (.0062, .0045), (.0052, .0058), (.0030, .0058), (.0026, .0025)], (.1365, .059 * math.cos(a), .059 * math.sin(a)), XD, 12))
share('Nuts', NU + [turned([(.0075, -.030), (.0075, .006), (.0055, .008), (.0055, .020), (.0040, .022)], (.112, .2275, 0), XD, 12)], DARK)

fine_ = [o for o in O if 'fine' in o]; coarse_ = [o for o in O if 'coarse' in o]; count = lambda L: sum(len(p.vertices) - 2 for o in L for p in o.data.polygons)
print('CLOSEUP', len(fine_), 'parts', count(fine_), 'triangles in place of', len(coarse_), 'with', count(coarse_))
for o in sorted(fine_, key=lambda o: -count([o]))[:14]: print('   ', o.name, count([o]))
