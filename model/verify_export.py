"""Re-imports every FBX into an empty scene and checks sizes, bones, weights and movement. Run: blender -b --factory-startup -P verify_export.py"""
import bpy,os,math
from mathutils import Vector,Matrix
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'export')
def pose(a,b,axis,ang=0,mv=0):
    p=a.pose.bones[b]; p.rotation_mode='XYZ'; r=[0,0,0]; r['XYZ'.index(axis)]=math.radians(ang); p.rotation_euler=r; l=[0,0,0]; l['XYZ'.index(axis)]=mv; p.location=l; bpy.context.view_layer.update()
def verts(m,g):
    e=m.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); i=m.vertex_groups[g].index; ids=[v.index for v in m.data.vertices if v.groups and v.groups[0].group==i]; return [m.matrix_world@e.vertices[q].co for q in ids]
box=lambda V:([round(min(v[i] for v in V),3) for i in range(3)],[round(max(v[i] for v in V),3) for i in range(3)])
for n in('Fennek_Body','Fennek_Turret','Fennek_GMW','Fennek_MG3','Fennek_M2','Fennek_FLW','Fennek_A1_Kit','Fennek_A2_Kit','Fennek_Wreck_A2','Fennek_Sensor','Fennek_Tripod','Fennek_Cable','Fennek_Hook','Fennek_Wheel','Fennek_Window_Covers','Fennek_Cover','Fennek_Cover_Door_L','Fennek_Cover_Door_R','Fennek_Wreck','Fennek_MG5','Fennek_Mast','Fennek_Sensor_BAA2','Fennek_JFST_Kit','Fennek_PI_Kit','Fennek_Wreck_JFST','Fennek_Wreck_PI','Fennek_Wreck_PIA2'):
    bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(D,n+'.fbx')); ob=list(bpy.data.objects)
    m=next(o for o in ob if o.name.startswith(n+'_LOD0')); a=next((o for o in ob if o.type=='ARMATURE'),None); print('==',n,'size',[round(q,3) for q in m.dimensions],'lods',sorted(o.name[-1] for o in ob if '_LOD' in o.name),'colliders',sum(o.name[:3] in('UCX','UBX','UTM') for o in ob),'no usage',[o.name for o in ob if o.name[:3] in('UCX','UBX','UTM') and not o.get('usage')],'sockets',sum(o.name.startswith('socket_') for o in ob),'uv',bool(m.data.uv_layers))
    if not a: print('  box',box([m.matrix_world@v.co for v in m.data.vertices])); continue
    for o in ob:
        if '_LOD' in o.name: bad=sum(len(v.groups)!=1 or abs(v.groups[0].weight-1)>1e-3 for v in o.data.vertices); print('  ',o.name,'verts',len(o.data.vertices),'wrong weights',bad) if bad else None
    print('  bones',[(b.name,b.parent.name if b.parent else None,[round(q,2) for q in a.matrix_world@b.head_local]) for b in a.data.bones])
    for b,ax,ang,mv in {'Fennek_Body':[('v_door_r01','Z',80,0),('v_door_l01','Z',-80,0),('v_hatch_left','X',95,0),('v_hatch_driver','X',95,0),('v_console','X',0,.24),('v_mirror_right','Z',75,0),('v_reel_flap','X',85,0)],'Fennek_Sensor':[('v_sensor_yaw','Z',90,0),('v_sensor_tilt','X',20,0)],'Fennek_Sensor_BAA2':[('v_sensor_yaw','Z',90,0),('v_sensor_tilt','X',20,0)],'Fennek_FLW':[('v_turret_gun','X',25,0),('v_hatch_gunner','X',95,0)],'Fennek_Turret':[('v_turret_gun','X',25,0),('v_hatch_gunner','X',95,0)],'Fennek_GMW':[]}.get(n,[]):
        g=b; r=box(verts(m,g)); pose(a,b,ax,ang,mv/a.matrix_world.to_scale()[0] if mv else 0); q=box(verts(m,g)); pose(a,b,ax); print('   move',b,r,'->',q)
