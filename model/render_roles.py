"""Quick pictures of any version. Run: blender -b fennek_functional.blend -P render_roles.py -- A1|A2|JFST|PI|PIA2 weapon view ..."""
import bpy,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fennek_look,fennek_modes; fennek_look.dress()
sc=bpy.context.scene; O=bpy.data.objects; sc.frame_set(1); A=sys.argv[sys.argv.index('--')+1:]; role,wp=A[:2]
for o in O: o.animation_data_clear()
for c in('Pivots','Points','Cover'): bpy.data.collections[c].hide_render=True
for c in('A2','Weapons_Alternative','Roles'): bpy.data.collections[c].hide_render=False
fennek_modes.show(role,wp)
if 'up' in A: A.remove('up'); O['Pivot_Mast_Lift'].location.z+=.88
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24; sc.render.resolution_x,sc.render.resolution_y=1100,740; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.72,.85,1); b.inputs[1].default_value=.9
l=O.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3.5; sc.collection.objects.link(l)
V={'all':((-4.6,7.4,2.3),(0,.1,1.25),46,205),'rear':((-3.4,-6.6,2.4),(0,-.6,1.45),46,-20),'rearr':((3.4,-6.6,2.4),(0,-.6,1.45),46,20),'door':((.55,-4.6,1.25),(.0,-2.4,1.15),62,10),'edge':((-1.2,-4.9,2.5),(.1,-2.4,1.75),55,-15),
   'head':((-.1,1.4,2.55),(-.76,-.7,2.2),75,190),'headb':((-2.0,-2.3,2.6),(-.76,-.7,2.2),75,-30),'roofl':((-2.7,-2.9,3.4),(-.7,-1.2,1.75),50,-40),'roofr':((1.6,-3.6,3.6),(-.5,-1.2,1.75),50,30),'gun':((-.7,2.6,2.75),(.6,.75,2.3),75,205),'gunr':((2.3,2.0,2.7),(.6,.75,2.35),75,150)}
for n in A[2:]:
    p,t,f,sun=V[n]; l.rotation_euler=(math.radians(48),0,math.radians(sun)); c=O.new(n,bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f
    sc.camera=c; sc.render.filepath=os.path.join(H,'renders','role_%s_%s.png'%(role,n)); bpy.ops.render.render(write_still=True)
