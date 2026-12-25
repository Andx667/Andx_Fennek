"""Renders of the functional model, closed and open. Run: blender -b fennek_functional.blend -P render_functional.py"""
import bpy,os,math
from mathutils import Vector
sc=bpy.context.scene;H=os.path.dirname(bpy.data.filepath);O=bpy.data.objects
for c in('Pivots','Points'): bpy.data.collections[c].hide_render=True
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=32;sc.render.resolution_x,sc.render.resolution_y=1400,930;sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.62,.72,.85,1);b.inputs[1].default_value=.9
l=O.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=3;l.rotation_euler=(math.radians(48),0,math.radians(205));sc.collection.objects.link(l)
p=O.new('pl',bpy.data.lights.new('pl','POINT'));p.data.energy=25;p.data.shadow_soft_size=.3;p.location=(0,.3,1.6);sc.collection.objects.link(p)
bpy.ops.mesh.primitive_plane_add(size=200);g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.22,.20,.17,1);g.data.materials.append(m)
def shot(n,p,t,lens,f,clip=.02):
    sc.frame_set(f);c=O.new(n,bpy.data.cameras.new(n));sc.collection.objects.link(c);c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.clip_start=clip;sc.camera=c
    sc.render.filepath=os.path.join(H,'renders','func_'+n+'.png');bpy.ops.render.render(write_still=True)
shot('closed',(-7,7.5,2.6),(-.1,.1,1.0),60,1)
shot('open',(-7,7.5,3.2),(-.1,.1,1.35),55,50)
shot('door',(4.6,-.6,1.9),(0,.35,1.0),50,50)
shot('roof',(-2.6,3.6,4.6),(-.1,.1,1.7),50,50)
shot('station',(2.6,2.6,2.75),(.45,.3,1.95),60,1)
shot('station_side',(6,.35,2.05),(.5,.35,1.98),95,1)
shot('mast',(-3.6,1.6,2.9),(-.7,-.6,2.3),45,50)
shot('inside_front',(0,-.72,1.5),(0,1.6,1.15),17,1)
shot('cut',(9,1.0,3.2),(0,.4,1.1),70,50,8.75)
