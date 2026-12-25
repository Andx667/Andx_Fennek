"""Interior views. Run: blender -b fennek_functional.blend -P render_interior.py [-- view ...]"""
import bpy,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fennek_look; fennek_look.dress()
sc=bpy.context.scene; O=bpy.data.objects
for c in('Pivots','Points'): bpy.data.collections[c].hide_render=True
g=bpy.data.materials['Glass']; g.surface_render_method='BLENDED'; next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].default_value=.12
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=32; sc.render.resolution_x,sc.render.resolution_y=1200,800; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.6
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.72,.85,1); b.inputs[1].default_value=1.1
l=O.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3; l.rotation_euler=(math.radians(48),0,math.radians(205)); sc.collection.objects.link(l)
for p_,e in(((0,.2,1.58),9),((0,1.15,1.6),5)): p=O.new('pl',bpy.data.lights.new('pl','POINT')); p.data.energy=e; p.data.shadow_soft_size=.25; p.location=p_; sc.collection.objects.link(p)
bpy.ops.mesh.primitive_plane_add(size=200); q=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.16,.17,.10,1); q.data.materials.append(m)
V={'seat_left':((-.46,-.06,1.44),(-.40,.6,1.27),18,1),'seat_right':((.46,-.06,1.44),(.40,.6,1.27),18,1),'both':((0,-.50,1.50),(0,.6,1.20),17,1),'driver':((0,.74,1.47),(.03,1.7,1.13),20,1),'dash_right':((-.05,.95,1.45),(.42,1.55,1.13),28,1),'overview':((-.05,-.55,1.52),(.02,1.6,1.10),16,1),'console':((.05,-.12,1.42),(0,.6,1.27),24,1),'rear_wall':((-.02,.30,1.42),(.12,-1.0,1.10),16,1),'door':((-3.2,-1.1,1.55),(-1.1,.55,1.0),40,50),'camera':((.9,-4.4,1.9),(0,-2.6,1.25),50,1),'side':((-6.5,-1.2,1.5),(0,-.1,1.05),45,1)}
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else V
for n in A:
    p,t,f,fr=V[n]; sc.frame_set(fr); c=O.new(n,bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; c.data.clip_start=.02; sc.camera=c
    if n in('driver',): O['Seat_Driver_Head'].hide_render=True
    sc.render.filepath=os.path.join(H,'renders','int_'+n+'.png'); bpy.ops.render.render(write_still=True)
