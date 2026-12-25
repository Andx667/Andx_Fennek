"""Looks for edges and recesses of one gun. blender -b fennek_functional.blend -P bake_guns.py -- M2|MG3|MG5|GMW   (fennek_bosa.blend: BoSA)   -> export/gun_<name>.png: red = recess, green = edge, blue = number of the material / 10"""
import bpy, os, sys
g = sys.argv[-1]; H = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene; SIZE = 2048
MATS = ['Gun_Black', 'Gun_Steel', 'Gun_Polymer', 'Gun_Tan', 'Gun_Brass', 'Gun_Copper', 'Gun_Round', 'Paint_Green', 'Lens_Glass']
G = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(g + '_')]
import time; t0 = time.time(); say = lambda *a: print('%5.1f s' % (time.time() - t0), *a, flush=True)
keep = set(G); bpy.data.batch_remove([o for o in bpy.data.objects if o not in keep and o.type in ('MESH', 'CURVE', 'FONT', 'LIGHT')]); say('others removed')      # one by one takes minutes
for c in bpy.data.collections: c.hide_render = c.hide_viewport = False
for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = lc.hide_viewport = False
im = bpy.data.images.new('gun', SIZE, SIZE, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'
for i, n in enumerate(MATS):
    m = bpy.data.materials.get(n)
    if not m: continue
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new
    ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 5; ao.inputs['Distance'].default_value = .035
    bev = N('ShaderNodeBevel'); bev.samples = 4; bev.inputs['Radius'].default_value = .0028
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['True Normal'], dot.inputs[1])
    e = N('ShaderNodeMath'); e.operation = 'SUBTRACT'; e.inputs[0].default_value = 1; L(dot.outputs['Value'], e.inputs[1]); e2 = N('ShaderNodeMath'); e2.operation = 'MULTIPLY'; e2.inputs[1].default_value = 5; e2.use_clamp = True; L(e.outputs[0], e2.inputs[0])
    v = N('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; L(ao.outputs['AO'], v.inputs[1])
    c = N('ShaderNodeCombineColor'); L(v.outputs[0], c.inputs[0]); L(e2.outputs[0], c.inputs[1]); c.inputs[2].default_value = (i + 1) / 10
    em = N('ShaderNodeEmission'); L(c.outputs[0], em.inputs[0]); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs[0]); t = N('ShaderNodeTexImage'); t.image = im; T.nodes.active = t
pr = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):            # graphics card if there is one
    try: pr.compute_device_type = kind; pr.get_devices()
    except Exception: continue
    dev = [d for d in pr.devices if d.type == kind]
    if dev:
        for d in pr.devices: d.use = d.type == kind
        sc.cycles.device = 'GPU'; print('BAKING ON', dev[0].name); break
sc.render.engine = 'CYCLES'; sc.cycles.samples = 3; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.bake.margin = 6; sc.render.bake.use_clear = False; bpy.ops.object.select_all(action='DESELECT')
for o in G: o.hide_render = False; o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = G[0]; bpy.ops.object.join(); say('joined'); bpy.ops.object.bake(type='EMIT'); say('baked')
im.filepath_raw = os.path.join(H, 'export', 'gun_%s.png' % g); im.file_format = 'PNG'; im.save(); print('GUN BAKED', g)
