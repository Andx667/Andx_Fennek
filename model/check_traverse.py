"""Weapon station through the full circle at several elevations: lists what the turning parts touch on the vehicle.
Run: blender -b fennek_functional.blend -P check_traverse.py -- A1|A2|JFST|PI|PIA2 GMW|MG3|M2|MG5 [open]   (open = roof hatches open)"""
import bpy,math,sys,os
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fennek_modes
a=sys.argv[sys.argv.index('--')+1:]; ROLE,W=a[0],a[1]; V='A2' if fennek_modes.flw(ROLE) else 'A1'; O=bpy.data.objects; sc=bpy.context.scene; sc.frame_set(1); R=math.radians
for o in O: o.animation_data_clear()
vl=bpy.context.view_layer
fennek_modes.show(ROLE,W)
if 'open' in a:
    for n in('Pivot_Hatch_Left','Pivot_Hatch_Driver','Pivot_FLW_Hatch' if V=='A2' else 'Pivot_Hatch_Gunner'): O[n].rotation_euler.x=R(95)
yaw,el=[O[n] for n in(('Pivot_FLW_Yaw','Pivot_FLW_Elevation') if V=='A2' else ('Pivot_WS_Yaw','Pivot_WS_Elevation'))]
el.constraints.clear(); yaw.constraints.clear(); vl.update()
out=fennek_modes.OUT[ROLE]; guns=tuple(g for g in fennek_modes.GUNS if g!=W+'_')
M=[o for o in O if o.type=='MESH' and o.users_collection and 'coarse' not in o and not o.name.startswith(('Bolt','Cover_Body','Cover_Door','Mark_')+out+guns)]
for o in M: o.hide_set(False)
dg=bpy.context.evaluated_depsgraph_get()
def up(o):
    while o: yield o; o=o.parent
inside=set(bpy.data.collections['Interior'].all_objects)
gun=[o for o in M if el in up(o)]; turn=[o for o in M if yaw in up(o) and o not in gun]; st=[o for o in M if yaw not in up(o) and o not in inside]
def tree(L):
    v=[];f=[];own=[]
    for o in L:
        me=o.evaluated_get(dg).to_mesh(); k=len(v); w=o.matrix_world; v+=[w@c.co for c in me.vertices]; f+=[tuple(i+k for i in p.vertices) for p in me.polygons]; own+=[o.name]*len(me.polygons)
    return BVHTree.FromPolygons(v,f),own
S=tree(st); res={}; rest=None
def hit(L):
    t,own=tree(L); return {(own[a],S[1][b]) for a,b in t.overlap(S[0])}
rest=hit(gun+turn); print('AT REST',sorted(rest)[:8])
for e in((-12,-6,0,10,25,40) if V=='A2' else (-12,-6,0,10,25,55)):
    el.rotation_euler.x=R(e)
    for y in range(0,360,10):
        yaw.rotation_euler.z=R(y); vl.update(); dg.update()
        for h in hit(gun if e else gun+turn)-rest: res.setdefault((e,)+h,[]).append(y)
print('RESULT',ROLE,W,'open' if 'open' in a else 'closed',len(res))
for k,v in sorted(res.items()): print('  elev',k[0],k[1],'x',k[2],'yaw',v)
