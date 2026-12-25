"""Lit renders of the detailed front. Camera files (fitted to ref 26) are read from the folder given after --"""
import bpy,json,os,sys,math
from mathutils import Matrix,Vector
S=sys.argv[-1];sc=bpy.context.scene;H=os.path.dirname(bpy.data.filepath)
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=32;sc.render.resolution_x,sc.render.resolution_y=1600,1066
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.1
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.62,.72,.85,1);b.inputs[1].default_value=.8
l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=3;l.data.angle=.03;l.rotation_euler=(math.radians(48),0,math.radians(205));sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=200);g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.22,.20,.17,1);g.data.materials.append(m)
def shot(name,mat,lens):
    c=bpy.data.objects.new(name,bpy.data.cameras.new(name));sc.collection.objects.link(c);c.matrix_world=mat;c.data.lens=lens;c.data.clip_end=2000;sc.camera=c;sc.render.filepath=os.path.join(H,'renders',name+'.png');bpy.ops.render.render(write_still=True)
for n in('26',):
    c=json.load(open(f'{S}/cam{n}.json'));m=Matrix(c['m']).to_4x4();m.translation=c['loc'];shot('detail_'+n,m,c['lens'])
def look(p,t):
    m=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();m.translation=p;return m
shot('detail_22',look((-8.2,9.2,2.0),(-.35,.25,1.0)),62)
shot('detail_side',look((-14,-.1,1.6),(0,-.1,1.1)),80)
l.rotation_euler=(math.radians(50),0,math.radians(-25))
shot('detail_rear',look((1.0,-9.5,1.75),(0,-1.5,1.1)),90)
shot('detail_rear34',look((-5.2,-7.6,2.9),(-.1,-.7,1.0)),62)
l.rotation_euler=(math.radians(48),0,math.radians(205))
shot('detail_roof07',look((-5.2,1.6,6.2),(-.1,-.4,1.2)),55)
shot('detail_station',look((-2.9,3.3,2.9),(.15,-.1,1.95)),60)
