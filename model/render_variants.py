"""Weapons and camouflage cover. Run: blender -b fennek_functional.blend -P render_variants.py [-- view ...]"""
import bpy,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fennek_look; fennek_look.dress()
sc=bpy.context.scene; O=bpy.data.objects; sc.frame_set(1)
for c in('Pivots','Points'): bpy.data.collections[c].hide_render=True
for m,(n,k) in {'Paint_Green':('Fennek_Paint_Flecktarn_BCR',.25),'Camo_Cover':('Fennek_Cover_BCA',.5)}.items():
    N=bpy.data.materials[m].node_tree; p=next(q for q in N.nodes if q.type=='BSDF_PRINCIPLED'); i=N.nodes.new('ShaderNodeTexImage'); i.image=fennek_look.img(n); i.projection='BOX'; g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs['Scale'].default_value=k; N.links.new(g.outputs['Position'],s.inputs[0]); N.links.new(s.outputs[0],i.inputs[0]); N.links.new(i.outputs[0],p.inputs['Base Color'])
    if m=='Camo_Cover':
        for l in list(p.inputs['Alpha'].links): N.links.remove(l)
        N.links.new(i.outputs[1],p.inputs['Alpha']); j=N.nodes.new('ShaderNodeTexImage'); j.image=fennek_look.img('Fennek_Cover_NMO','Non-Color'); j.projection='BOX'; N.links.new(s.outputs[0],j.inputs[0]); x=N.nodes.new('ShaderNodeCombineColor'); y=N.nodes.new('ShaderNodeSeparateColor'); N.links.new(j.outputs[0],y.inputs[0]); N.links.new(y.outputs[0],x.inputs[0]); N.links.new(y.outputs[1],x.inputs[1]); x.inputs[2].default_value=.95; q=N.nodes.new('ShaderNodeBump'); q.inputs['Distance'].default_value=.02; N.links.new(j.outputs[1],q.inputs['Height']); N.links.new(q.outputs[0],p.inputs['Normal'])
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=48; sc.render.resolution_x,sc.render.resolution_y=1200,800; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.72,.85,1); b.inputs[1].default_value=.9
l=O.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3.5; sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=200); q=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.20,.20,.15,1); q.data.materials.append(m)
V={'cover_front':((-5.4,7.2,2.6),(-.1,.1,1.05),55,205,1,'GMW',1),'cover_rear':((5.2,-7.2,2.8),(.1,-.1,1.05),55,25,1,'GMW',1),'cover_door':((-7,3,2.4),(-.1,.1,1.05),55,235,1,'M2',50),'gmw':((-1.3,3.3,2.7),(.42,.65,2.05),55,205,0,'GMW',1),'mg3':((-1.3,3.3,2.7),(.42,.65,2.05),55,205,0,'MG3',1),'m2':((-1.3,3.3,2.7),(.42,.65,2.05),55,205,0,'M2',1)}
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else V
for n in A:
    p,t,f,sun,cov,wp,fr=V[n]; sc.frame_set(fr); l.rotation_euler=(math.radians(48),0,math.radians(sun)); bpy.data.collections['Cover'].hide_render=not cov; bpy.data.collections['Weapons_Alternative'].hide_render=False
    for o in O:
        if o.name.startswith(('GMW_','MG3_','M2_','Cover_')): o.hide_set(False)
        if o.name.startswith(('GMW_','MG3_','M2_')): o.hide_render=not o.name.startswith(wp+'_')
    c=O.new(n,bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sc.camera=c; sc.render.filepath=os.path.join(H,'renders','var_'+n+'.png'); bpy.ops.render.render(write_still=True)
