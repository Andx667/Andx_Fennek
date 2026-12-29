"""Wear maps for the paint sheet: looks at the hull from all sides and stores red = recess (ambient occlusion), green = outer edge, blue = height above ground.
Usage: blender -b fennek_functional.blend -P bake_wear.py   -> export/wear_<view>.png, read by make_textures.py. Sheet layout: camo_pattern.py"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
H = os.path.dirname(bpy.data.filepath); sys.path.insert(0, H); import camo_pattern as CP
PM = 4096 / CP.SHEET / 2                      # half the resolution of the sheet is enough
SKIP = ('Tyre', 'Tread', 'Rim', 'Nuts', 'Hub', 'WS_', 'FLW', 'MG', 'GMW', 'M2_', 'Mast', 'Sensor', 'A2_', 'JF_', 'PI_', 'BAA2', 'Cover', 'Mirror', 'Winch', 'Antenna', 'Tripod', 'Cable', 'Convoy', 'Smoke', 'Wheel', 'Shackle', 'Hook', 'Guard', 'Mark_')
sc = bpy.context.scene; keep = {o.name for o in bpy.data.collections['Fennek'].all_objects}
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE', 'FONT', 'LIGHT'): o.hide_render = o.name not in keep or o.name.startswith(SKIP) or 'fine' in o or o.type == 'LIGHT'; o.hide_viewport = False
m = bpy.data.materials.new('Wear'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new
ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = .16
bev = N('ShaderNodeBevel'); bev.samples = 6; bev.inputs['Radius'].default_value = .014
geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['True Normal'], dot.inputs[1])
e = N('ShaderNodeMath'); e.operation = 'SUBTRACT'; e.inputs[0].default_value = 1; L(dot.outputs['Value'], e.inputs[1])
e2 = N('ShaderNodeMath'); e2.operation = 'MULTIPLY'; e2.inputs[1].default_value = 5; e2.use_clamp = True; L(e.outputs[0], e2.inputs[0])
pos = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], pos.inputs[0]); hz = N('ShaderNodeMath'); hz.operation = 'DIVIDE'; hz.inputs[1].default_value = 2; L(pos.outputs[2], hz.inputs[0])
inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L(ao.outputs['AO'], inv.inputs[1])
c = N('ShaderNodeCombineColor'); L(inv.outputs[0], c.inputs[0]); L(e2.outputs[0], c.inputs[1]); L(hz.outputs[0], c.inputs[2])
em = N('ShaderNodeEmission'); L(c.outputs[0], em.inputs[0]); out = N('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
bpy.context.view_layer.material_override = m
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1; sc.render.use_compositing = False; sc.render.use_sequencer = False
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.film_transparent = False; sc.render.resolution_percentage = 100
cam = bpy.data.objects.new('wearcam', bpy.data.cameras.new('wearcam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 40
# image right and up in vehicle axes, as the sheet stores them (right side and rear are stored mirrored)
AX = {'L': ((0, 1, 0), (0, 0, 1), (-1, 0, 0)), 'R': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'T': ((0, 1, 0), (1, 0, 0), (0, 0, 1)), 'F': ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 'A': ((1, 0, 0), (0, 0, 1), (0, -1, 0))}
for v, (r, u, d) in AX.items():
    _, _, w, h = CP.AREA[v]; r, u, d = map(Vector, (r, u, d)); o0 = {'L': (0, CP.Y0, CP.Z0), 'R': (0, CP.Y0, CP.Z0), 'T': (CP.X0, CP.Y0, 0)}.get(v, (CP.X0, 0, CP.Z0))
    mid = Vector(o0) + r * w / 2 + u * h / 2 + d * 12; flip = r.cross(u).dot(d) < 0; rr = -r if flip else r
    cam.matrix_world = Matrix.Translation(mid) @ Matrix((rr, u, d)).transposed().to_4x4(); cam.data.ortho_scale = max(w, h); sc.render.resolution_x = round(w * PM); sc.render.resolution_y = round(h * PM)
    f = sc.render.filepath = os.path.join(H, 'export', 'wear_%s.png' % v); bpy.ops.render.render(write_still=True)
    if flip:
        im = bpy.data.images.load(f, check_existing=False); import numpy as np; a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], -1)[:, ::-1]; im.pixels = a.ravel(); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
    print('WEAR', v, sc.render.resolution_x, sc.render.resolution_y, 'mirrored' if flip else '')
