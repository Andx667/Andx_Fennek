"""Moves every pivot through its range and lists parts that newly touch. Run: blender -b fennek_functional.blend -P check_motion.py [-- A1|A2|JFST|PI|PIA2] [GMW|MG3|M2|MG5]"""
import bpy,math,sys
from mathutils.bvhtree import BVHTree
O=bpy.data.objects; sc=bpy.context.scene; sc.frame_set(1)
for o in O: o.animation_data_clear()
dg=bpy.context.evaluated_depsgraph_get(); geo={}
M=[o for o in O if o.type=='MESH' and o.users_collection and 'coarse' not in o and not o.name.startswith(('Bolt','Cover_Body','Cover_Door','Mark_'))]
WP=sys.argv[-1] if sys.argv[-1] in('MG3','M2','MG5') else 'GMW'; ROLE=next((a for a in sys.argv if a in('A2','JFST','PI','PIA2')),'A1'); A2=ROLE in('A2','PIA2'); H_=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path.insert(0,H_)
import fennek_modes; fennek_modes.show(ROLE,WP); M=[o for o in M if not o.name.startswith(fennek_modes.OUT[ROLE]+tuple(g for g in fennek_modes.GUNS if g!=WP+'_'))]
for o in M: o.hide_set(False)
dg=bpy.context.evaluated_depsgraph_get()
for o in M:
    me=o.evaluated_get(dg).to_mesh(); geo[o.name]=([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
def tree(o): v,f=geo[o.name]; w=o.matrix_world; return BVHTree.FromPolygons([w@c for c in v],f)
def kids(p): return [o for o in p.children_recursive if o.type=='MESH' and o.name in geo]
def run(name,path,i,vals):
    p=O[name]; mv=kids(p); st=[o for o in M if o not in mv]; sc.view_layers[0].update(); T={o.name:tree(o) for o in st}
    hit=lambda:{(a.name,b) for a in mv for t in[tree(a)] for b,q in T.items() if t.overlap(q)}
    rest=hit(); base=getattr(p,path)[i]; bad={}
    for v in vals:
        getattr(p,path)[i]=base+v; sc.view_layers[0].update()
        for h in hit()-rest: bad.setdefault(h,[]).append(round(math.degrees(v)) if path[0]=='r' else round(v,2))
    getattr(p,path)[i]=base; sc.view_layers[0].update(); print('MOVE',name,'parts',len(mv),'->','clear' if not bad else '')
    for h,v in sorted(bad.items()): print('    ',h,v[0],'..',v[-1],'n',len(v))
GH,WY,WE=('Pivot_FLW_Hatch','Pivot_FLW_Yaw','Pivot_FLW_Elevation') if A2 else ('Pivot_Hatch_Gunner','Pivot_WS_Yaw','Pivot_WS_Elevation'); R=math.radians; r='rotation_euler'
ONLY=ROLE!='JFST' and (WP!='GMW' or A2)
if not ONLY: run('Pivot_Door_R',r,2,[R(a) for a in range(5,86,10)]); run('Pivot_Door_L',r,2,[R(-a) for a in range(5,86,10)])
run('Pivot_Hatch_Driver',r,0,[R(a) for a in range(2,101,7)]+[R(100)]); run(GH,r,0,[R(a) for a in range(2,101,7)]+[R(100)]); run('Pivot_Hatch_Left',r,0,[R(a) for a in range(2,101,7)]+[R(100)])
if not ONLY: run('Pivot_Mirror_R',r,2,[R(a) for a in range(5,76,10)]); run('Pivot_Mirror_L',r,2,[R(-a) for a in range(5,76,10)])
if not ONLY: run('Pivot_Reel_Flap',r,0,[R(a) for a in range(5,86,8)]); run('Pivot_Mast_Lift','location',2,[.05,.2,.5,.88])
if not ONLY: run('Pivot_Sensor_Yaw',r,2,[R(a) for a in range(15,360,15)]); run('Pivot_Sensor_Tilt',r,0,[R(a) for a in(-20,-10,10,20)])
run(WY,r,2,[R(a) for a in range(15,360,15)]); run(WE,r,0,[R(a) for a in((-12,-6,10,20,30,36,40) if A2 else (-10,-5,5,10,15,20,25))])
if A2: run('Pivot_Mast_Lift','location',2,[.05,.2,.5,.88]); run('Pivot_Door_R',r,2,[R(a) for a in range(5,86,20)]); run('Pivot_Reel_Flap',r,0,[R(a) for a in range(5,86,16)])
O['Pivot_Hatch_Left'].rotation_euler.x=R(95);O[GH].rotation_euler.x=R(95);O['Pivot_Hatch_Driver'].rotation_euler.x=R(95);print('--- hatches open')
run(WY,r,2,[R(a) for a in range(15,360,15)]); run('Pivot_Sensor_Yaw',r,2,[R(a) for a in range(15,360,15)])
O['Pivot_Mast_Lift'].location.z+=.88;sc.view_layers[0].update();dg.update()
o=O['Sensor_Hood'];ROLE in('A1','A2') and print('RAISED hood top',round(max((o.matrix_world@v).z for v in geo[o.name][0]),3),'tube bottom',round(min((O['Mast_Tube_Inner'].matrix_world@v).z for v in geo['Mast_Tube_Inner'][0]),3))
