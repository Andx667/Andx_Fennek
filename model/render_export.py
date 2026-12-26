"""Assembles the exported FBX files like the game does and renders the paint schemes. Run: blender -b --factory-startup -P render_export.py [-- Flecktarn Green ...]"""
import bpy,os,sys,math,glob
from mathutils import Vector,Matrix
H=os.path.dirname(os.path.abspath(__file__)); X=os.path.join(H,'export')
bpy.ops.wm.read_homefile(use_empty=True); sc=bpy.context.scene; O=bpy.data.objects
def load(n,M=None,parent=None):
    s=set(O); bpy.ops.import_scene.fbx(filepath=os.path.join(X,n+'.fbx')); new=[o for o in O if o not in s]
    for o in new:
        if o.type=='MESH' and not o.name.split('.')[0].endswith('_LOD0'): o.hide_render=True
    bpy.context.view_layer.update()
    if M is not None:
        for o in [o for o in new if o.parent not in new]: o.matrix_world=M@o.matrix_world
        bpy.context.view_layer.update()
    return new
at=lambda a,b: Matrix.Translation(a.matrix_world@a.pose.bones[b].head)
arm=lambda L: next(o for o in L if o.type=='ARMATURE')
b=arm(load('Fennek_Body')); t=arm(load('Fennek_Turret',at(b,'v_turret_slot'))); GUN_={}; load('Fennek_A1_Kit'); S=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['Flecktarn','Green','Tropentarn','Winter','Cover','Wreck']
for g_ in('GMW','M2'): GUN_[g_]=load('Fennek_'+g_,at(t,'v_weapon_slot'))
load('Fennek_Sensor',at(b,'v_sensor_slot')); BASE=set(O)-set(GUN_['M2']); COVR=[]
if 'Cover' in S: COVR=load('Fennek_Cover')+load('Fennek_Cover_Door_L',at(b,'v_door_l01'))+load('Fennek_Cover_Door_R',at(b,'v_door_r01'))
WRK=load('Fennek_Wreck') if 'Wreck' in S else []
for w in('l01','r01','l02','r02'): BASE|=set(load('Fennek_Wheel',at(b,'v_wheel_'+w)@(Matrix.Rotation(math.pi,4,'Z') if w[0]=='l' else Matrix())))
def img(n,cs): i=bpy.data.images.load(os.path.join(X,'Textures',n+'.tif'),check_existing=True); i.colorspace_settings.name=cs; i.alpha_mode='CHANNEL_PACKED'; return i
sys.path.insert(0,H); import fennek_look; V_={'cover':0,'MG3':0}
nodes=[]
def dress():
    fennek_look.dress()
    for m in bpy.data.materials:
        if m.name.split('.')[0]=='Paint_Exterior':
            m.use_nodes=True; T=m.node_tree; p=next(n for n in T.nodes if n.type=='BSDF_PRINCIPLED'); i=T.nodes.new('ShaderNodeTexImage'); T.links.new(i.outputs[0],p.inputs['Base Color']); T.links.new(i.outputs[1],p.inputs['Roughness']); nodes.append(i)
        if m.name.split('.')[0]=='Glass': next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].default_value=.35
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=32; sc.render.resolution_x,sc.render.resolution_y=1100,730; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; g=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); g.inputs[0].default_value=(.62,.72,.85,1); g.inputs[1].default_value=.9
l=O.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3.5; sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=200); q=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.22,.20,.17,1); q.data.materials.append(m)
c=O.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c
def shot(n,p,t,f,sun):
    l.rotation_euler=(math.radians(48),0,math.radians(sun)); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sc.render.filepath=os.path.join(H,'renders','paint_'+n+'.png'); bpy.ops.render.render(write_still=True)
dress(); L0={o for o in O if o.type=='MESH' and (o.name.split('.')[0].endswith('_LOD0'))}
for s in S:
    for i in nodes: i.image=fennek_look.img('Fennek_Paint_%s_BCR'%(s if s in('Green','Tropentarn','Winter') else 'Flecktarn'))
    for o in L0: o.hide_render=(o in WRK)!=(s=='Wreck') or (o in COVR and s!='Cover') or (o in GUN_['M2'] and s!='Cover') or (o in GUN_['GMW'] and s=='Cover')
    shot(s,(-6.5,7.5,2.7),(-.1,.1,1.05),60,205)
    if s in('Flecktarn','Cover'): shot(s+'_rear',(5.5,-7.5,2.7),(.1,-.1,1.05),60,25)
    if s=='Flecktarn': shot('Flecktarn_front',(.9,5.6,1.5),(0,2.2,1.05),50,170)
    if s=='Flecktarn': shot('Flecktarn_back',(.35,-6.6,1.45),(0,-2.5,1.05),55,10); shot('Flecktarn_top',(-3.4,1.2,6.2),(-.1,-.1,1.4),45,205); shot('Flecktarn_wheel',(-3.6,-1.0,.95),(-1.2,-1.35,.75),50,250); shot('Flecktarn_side',(-13,0,1.2),(0,-.05,1.0),75,250); shot('Flecktarn_right',(13,0,1.2),(0,-.05,1.0),75,110)
