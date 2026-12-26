"""Fennek 1A2. Run: blender -b fennek_functional.blend -P render_a2.py [-- M2|GMW|MG3] [view ...]"""
import bpy,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fennek_look; fennek_look.dress()
sc=bpy.context.scene; O=bpy.data.objects; sc.frame_set(1); A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
wp=A.pop(0) if A and A[0] in('M2','GMW','MG3') else 'M2'
for o in O: o.animation_data_clear()
for c in('Pivots','Points','Cover'): bpy.data.collections[c].hide_render=True
for c in('A2','Weapons_Alternative'): bpy.data.collections[c].hide_render=False
import fennek_modes; fennek_modes.a2(wp)
N=bpy.data.materials['Paint_Green'].node_tree; p=next(q for q in N.nodes if q.type=='BSDF_PRINCIPLED'); i=N.nodes.new('ShaderNodeTexImage'); i.image=fennek_look.img('Fennek_Paint_Flecktarn_BCR'); i.projection='BOX'; g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs['Scale'].default_value=.25; N.links.new(g.outputs['Position'],s.inputs[0]); N.links.new(s.outputs[0],i.inputs[0])
PL=bpy.data.materials['Paint_Green'].copy(); q=PL.node_tree; b=next(n for n in q.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(b.inputs['Base Color'].links): q.links.remove(l)
b.inputs['Base Color'].default_value=(.075,.105,.05,1)
for o in O:
    if o.type=='MESH' and o.name.startswith(('FLW_','A2_','M2_','GMW_','MG3_')) and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='Paint_Green': o.material_slots[0].link='OBJECT'; o.material_slots[0].material=PL
N.links.new(i.outputs[0],p.inputs['Base Color'])
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=32; sc.render.resolution_x,sc.render.resolution_y=1100,740; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.72,.85,1); b.inputs[1].default_value=.9
l=O.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3.5; sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=200); q=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.20,.20,.15,1); q.data.materials.append(m)
V={'all':((-4.6,7.4,2.3),(0,.1,1.15),50,205),'right':((9.5,.3,1.9),(0,0,1.2),50,120),'station':((-.3,3.5,2.75),(.60,.65,2.18),62,205),'stationl':((-2.3,1.6,2.9),(.45,.65,2.15),62,235),'stationb':((-.5,-2.2,3.3),(.5,.4,2.1),50,330),'bow':((-2.1,5.2,2.0),(-.2,2.4,1.0),50,205),'bowf':((0,6.6,1.5),(0,2.4,1.05),62,190),'rear':((3.4,-6.4,2.7),(0,-1.2,1.25),50,25),'rearc':((-.5,-4.7,2.2),(.05,-2.5,1.6),60,10)}
for n in A or V:
    p,t,f,sun=V[n]; l.rotation_euler=(math.radians(48),0,math.radians(sun)); c=O.new(n,bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sc.camera=c; sc.render.filepath=os.path.join(H,'renders','a2_'+n+'.png'); bpy.ops.render.render(write_still=True)
