"""Stage 3: turns fennek_functional.blend into game assets: Fennek_Body, Fennek_Turret, Fennek_GMW, Fennek_Wheel (.fbx in export/).
Names and FBX settings follow Enfusion Blender Tools (shipped with Arma Reforger Tools): *_LODn, UCX_/UBX_/UTM_ colliders with 'usage', socket_*.
Run: blender -b fennek_functional.blend -P export_fennek.py"""
import bpy,bmesh,os,sys,math
from mathutils import Matrix,Vector
O=bpy.data.objects; sc=bpy.context.scene; H=os.path.dirname(bpy.data.filepath); OUT=os.path.join(H,'export'); os.makedirs(OUT,exist_ok=True)
sc.frame_set(1)
for o in O: o.animation_data_clear(); o.hide_set(False)
bpy.context.view_layer.update()
SRC=[o for o in O if o.type=='MESH' and o.users_collection]; PT=[o for o in bpy.data.collections['Points'].objects]
for d in O['Screen_Rear_View'].data.uv_layers.active.data: d.uv.x=1-d.uv.x      # the live picture is mirrored, like a rear-view mirror
GM={k:(bpy.data.materials.get(k) or bpy.data.materials.new(k)) for k in('metal_1mm_BF7032579F3C450F','engine_0B9EB7B9C8DCC6A5','fuel_tank_2E934203697527B6','vehicle_battery_5D38201F93B9DE65','differential_427C6C77966E41CB','driveshaft_BAD01E74E21D5031','rubber_tire_8F1BCCA995D7FA4B','rubber_tire_4mm_min_C2BF4F9689827271','glass_4mm_979682359EDD197C','armor_14mm_clamp_436E9BE1E8BD1D53','glass_armored_15mm_C97BA59A04D0889A')}
PL=bpy.data.materials['Plate_White'].copy(); PL.name='Number_Plate'
for n in('Plate_Front','Plate_Rear'): O[n].data.materials[0]=PL
bpy.data.materials['Paint_Green'].name='Paint_Exterior'   # carries the camouflage
SHEET='metal_1mm_BF7032579F3C450F'                        # weapons, sensors and other thin parts
ARMOUR='armor_14mm_clamp_436E9BE1E8BD1D53'; GLASS='glass_armored_15mm_C97BA59A04D0889A'      # hull, doors and hatches; windows: keep out rifle and machine gun fire, not .50 (estimate)
W=lambda n:O[n].matrix_world.copy()
BODY=[('v_root',None,Matrix()),('v_body','v_root',Matrix.Translation((0,0,.5)))]
BODY+=[(b,'v_body',W(p)) for b,p in(('v_door_l01','Pivot_Door_L'),('v_door_r01','Pivot_Door_R'),('v_hatch_driver','Pivot_Hatch_Driver'),('v_hatch_left','Pivot_Hatch_Left'),('v_mirror_left','Pivot_Mirror_L'),('v_mirror_right','Pivot_Mirror_R'),('v_steering_wheel','Pivot_Steering_Wheel'),('v_mast_lift','Pivot_Mast_Lift'),('v_console','Pivot_Console'))]
BODY+=[('v_sensor_slot','v_mast_lift',W('Pivot_Sensor_Yaw')),('v_reel_flap','v_body',W('Pivot_Reel_Flap')),('v_turret_slot','v_body',W('Pivot_WS_Yaw'))]
for i,w in enumerate(('FL','FR','RL','RR'),1):
    m=Matrix.Translation(W('Wheel_'+w).translation); n_=('l' if m.translation.x<0 else 'r')+('01' if m.translation.y>0 else '02'); BODY+=[('v_suspension_'+n_,'v_body',m)]+([('v_rotator_'+n_,'v_suspension_'+n_,m)] if n_[1:]=='01' else [])+[('v_wheel_'+n_,('v_rotator_' if n_[1:]=='01' else 'v_suspension_')+n_,m)]   # the rotator steers
TUR=[('v_root',None,W('Pivot_WS_Yaw')),('v_turret_base','v_root',W('Pivot_WS_Yaw')),('v_hatch_gunner','v_turret_base',W('Pivot_Hatch_Gunner')),('v_seat_gunner','v_root',Matrix.Translation(O['Seat_Right'].matrix_world.translation)),('v_turret_gun','v_turret_base',W('Pivot_WS_Elevation')),('v_weapon_slot','v_turret_gun',W('Mount_Weapon'))]
SEN=[('v_root',None,W('Pivot_Sensor_Yaw')),('v_sensor_yaw','v_root',W('Pivot_Sensor_Yaw')),('v_sensor_tilt','v_sensor_yaw',W('Pivot_Sensor_Tilt'))]      # comes off the mast
FLW=[('v_root',None,W('Pivot_WS_Yaw')),('v_turret_base','v_root',W('Pivot_FLW_Yaw')),('v_hatch_gunner','v_root',W('Pivot_FLW_Hatch')),('v_seat_gunner','v_root',Matrix.Translation(O['Seat_Right'].matrix_world.translation)),('v_turret_gun','v_turret_base',W('Pivot_FLW_Elevation')),('v_weapon_slot','v_turret_gun',W('Mount_FLW'))]      # 1A2: hatch fixed to the roof
GUN=[('w_root',None,W('Mount_Weapon'))]
P2B={'Pivot_FLW_Yaw':'v_turret_base','Pivot_FLW_Elevation':'v_turret_gun','Mount_FLW':'v_weapon_slot','Pivot_FLW_Hatch':'v_hatch_gunner','Pivot_Door_L':'v_door_l01','Pivot_Door_R':'v_door_r01','Pivot_Hatch_Driver':'v_hatch_driver','Pivot_Hatch_Left':'v_hatch_left','Pivot_Mirror_L':'v_mirror_left','Pivot_Mirror_R':'v_mirror_right','Pivot_Steering_Wheel':'v_steering_wheel','Pivot_Mast_Lift':'v_mast_lift','Pivot_Sensor_Yaw':'v_sensor_yaw','Pivot_Sensor_Tilt':'v_sensor_tilt','Pivot_WS_Yaw':'v_turret_base','Pivot_Hatch_Gunner':'v_hatch_gunner','Pivot_WS_Elevation':'v_turret_gun','Mount_Weapon':'w_root','Pivot_Console':'v_console','Pivot_Reel_Flap':'v_reel_flap','Pivot_Tripod':'t_tripod','Pivot_CableSeg':'t_cable','Pivot_WinchHook':'t_hook','Fennek_ROOT':'v_body'}
sys.path.insert(0,H); from fennek_modes import MAST
A1KIT=('Smoke_','Barrel_Rest','Rear_Camera')               # only on the 1A1
def bone(o):
    if o.name.startswith('FLW_') and o.parent and o.parent.name=='Fennek_ROOT': return 'v_root'
    p=o.parent
    while p and p.name not in P2B:
        if p.name.startswith('Wheel_'): return p.name
        p=p.parent
    return P2B[p.name] if p else 'v_body'
tset={b for b,_,_ in TUR}
def asset(o):
    if o.name.startswith(('MG3_','M2_','MG5_','Cover_')): return o.name.split('_')[0]
    if o.name=='Screen_BMS_View': return 'BMS'      # own model: the Bundeswehr Mod draws its map on the whole entity
    if o.name.startswith('FLW_'): return 'FLW'
    if o.name.startswith('A2_'): return 'A2_Kit'
    if o.name.startswith('JF_'): return 'JFST_Kit'
    if o.name.startswith('PI_'): return 'PI_Kit'
    if o.name.startswith('BAA2_'): return 'Sensor_BAA2'
    if o.name.startswith(MAST): return 'Mast'      # own model, the Pionier has none
    if o.name.startswith(A1KIT): return 'A1_Kit'
    b=bone(o); return 'Wheel' if b.startswith('Wheel') else 'GMW' if b=='w_root' else 'Turret' if b in tset else {'v_sensor_yaw':'Sensor','v_sensor_tilt':'Sensor','t_tripod':'Tripod','t_cable':'Cable','t_hook':'Hook'}.get(b,'Body')
diag={o.name:(o.matrix_world.to_3x3()@Vector(o.dimensions)).length if False else Vector(o.dimensions).length for o in SRC}
def coll(n): c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
# plain-colour parts share one material and one small texture: fewer draw calls. palette.json feeds make_palette_texture.py
import json
PALETTE=[n for n in ('Rubber_Black','Dark_Steel','Steel','Screen','Interior_Paint','Seat_Fabric','Lamp','Lens_Glass','Light_Orange','Light_Red','Plate_White','Interior_Foam','Interior_Liner','Interior_Dash','Seat_Leather','Canvas','Interior_Green','Hose_Blue','Mirror_Glass','Brass','Dome_Sand','Lens_Violet','Strap_Web','Gun_Steel','Lens_Coated','Cover_Vinyl') if n in bpy.data.materials]
GUNS_=('M2','MG3','MG5','GMW'); GUNM={g:bpy.data.materials.new('Gun_'+g) for g in GUNS_}
KEEPUV={'Gun_'+g for g in GUNS_}|{'Interior_Panels','Screen_Rear','Screen_Thermal','Screen_Weapon','Screen_BMS','Markings','Window_Mesh','Window_Mesh_In'}|{m.name for m in bpy.data.materials if m.name.startswith(('Sign_','Plate_Digit'))}; NC,NR=8,4
def _bsdf(m): n=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); return [round(v,4) for v in n.inputs['Base Color'].default_value[:3]]+[round(n.inputs['Roughness'].default_value,3),round(n.inputs['Metallic'].default_value,3)]
json.dump({'grid':[NC,NR],'swatches':{n:_bsdf(bpy.data.materials[n]) for n in PALETTE}},open(os.path.join(H,'palette.json'),'w'),indent=1)
PARTS=bpy.data.materials.new('Vehicle_Parts'); CLEAN=bpy.data.materials.new('Vehicle_Parts_Clean'); LENSES=bpy.data.materials.new('Vehicle_Lens')      # clean: weapon stations and sensors, lens: no dust at all
SHINY={'Lens_Glass','Lens_Violet','Lens_Coated','Mirror_Glass','Lamp'}
def palette(me,clean=False):
    """after uvbox: points every plain-colour face at its swatch and merges the material slots"""
    uv=me.uv_layers['UVMap'].data; names=[m.name if m else '' for m in me.materials]; ix={i:PALETTE.index(n) for i,n in enumerate(names) if n in PALETTE}
    if not ix: return
    me.materials.append(CLEAN if clean else PARTS); me.materials.append(LENSES); P_=len(me.materials)-2; G_={i for i,n in enumerate(names) if n in SHINY}; cab=me.attributes.get('cabin')
    for p in me.polygons:
        k=ix.get(p.material_index)
        if k is None: continue
        cu,cv=(k%NC+.5)/NC,1-(k//NC+.5)/NR
        for l in p.loop_indices: u,v=uv[l].uv; uv[l].uv=(cu+u*.060,cv+v*.120)      # +-3 m stays inside the swatch
        p.material_index=P_+(p.material_index in G_ and not(cab and cab.data[p.index].value))
    used={p.material_index for p in me.polygons}
    for i in reversed(range(len(me.materials))):
        if i not in used: me.materials.pop(index=i)
sys.path.insert(0,H); import camo_pattern as CP
PLAIN,LID=bpy.data.materials.new('Paint_Plain'),bpy.data.materials.new('Paint_Lid')      # helpers while joining: plain green parts and black hatch lids
def scheme(o,me):
    """wheels, weapon station, weapons and sensor are plain green, hatch lids black, the rest carries the pattern"""
    b=bone(o) if not o.name.startswith(('MG3_','M2_','MG5_')) else 'w_root'; k=me.materials.find('Paint_Exterior')
    if k<0: return
    if o.name.startswith(('Hatch_Lid','FLW_Hatch_Lid')): me.materials[k]=LID
    elif o.name.startswith('Convoy_') or o.name.startswith('A2_') or b in tset or b=='w_root' or b.startswith('Wheel_') or b in('v_mast_lift','v_sensor_yaw','v_sensor_tilt'): me.materials[k]=PLAIN
def paintuv(me,uv):
    ix={n:me.materials.find(n) for n in('Paint_Exterior','Paint_Plain','Paint_Lid')}; V=me.vertices
    for p in me.polygons:
        n=next((n for n,i in ix.items() if i>=0 and i==p.material_index),None)
        if not n: continue
        c=p.center; well=n=='Paint_Exterior' and abs(c.x)<1.15 and abs(abs(c.y)-1.44)<.72 and c.z<1.24 and c.y<1.98      # wheel arches are plain green inside
        if well: n='Paint_Plain'
        f=CP.place(p.center,p.normal) if n=='Paint_Exterior' else CP.plain('P' if n=='Paint_Plain' else 'K',p.center,p.normal)
        for l in p.loop_indices: uv[l].uv=f(V[me.loops[l].vertex_index].co)
    names=[m.name for m in me.materials]
    if ix['Paint_Plain']<0 and ix['Paint_Lid']<0: return
    if ix['Paint_Exterior']<0: me.materials.append(bpy.data.materials['Paint_Exterior']); names.append('Paint_Exterior')
    k=names.index('Paint_Exterior')
    for p in me.polygons:
        if names[p.material_index] in('Paint_Plain','Paint_Lid'): p.material_index=k
    for i in reversed(range(len(names))):
        if names[i] in('Paint_Plain','Paint_Lid'): me.materials.pop(index=i)
def uvbox(me):
    """box-projected UVs, 4 m per tile, for the tiling camouflage; number plates fill 0..1"""
    while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
    uv=(me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data; keep={i for i,m in enumerate(me.materials) if m and m.name in KEEPUV}
    for p in me.polygons:
        if p.material_index in keep: continue
        i=max(range(3),key=lambda q:abs(p.normal[q])); a,b=[q for q in range(3) if q!=i]
        for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; uv[l].uv=(c[a]*.25,c[b]*.25)
    paintuv(me,uv)
    k=me.materials.find('Number_Plate')
    for s in(1,-1):
        P=[p for p in me.polygons if p.material_index==k and p.normal.y*s>.5 and p.center.y*s>0] if k>=0 else []
        if not P: continue
        C=[me.vertices[v].co for p in P for v in p.vertices]; x0,x1,z0,z1=min(c.x for c in C),max(c.x for c in C),min(c.z for c in C),max(c.z for c in C)
        for p in P:
            for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; u=(c.x-x0)/(x1-x0); uv[l].uv=(1-u if s>0 else u,(c.z-z0)/(z1-z0))
INSIDE={o.name for o in bpy.data.collections['Interior'].all_objects}; FINE=('Loom','Foot_Net','Tie_','CDet','Headset','Radio_Lead','Radio_Cord','Overhead_Lead','Visor_Rod')+tuple('Seat_%s_%s'%(t,p) for t in('Driver','Left','Right') for p in('Seam','Rib','Lever','Slide'))
def uv2(me):
    """second UV set in metres: the materials tile dust and mud with it, also on parts with a plain colour"""
    act=me.uv_layers.active_index; u=me.uv_layers.new(name='UV_Metres').data; V=me.vertices
    for p in me.polygons:
        ax=max(range(3),key=lambda q:abs(p.normal[q])); i,j=((1,2),(0,2),(0,1))[ax]
        for l in p.loop_indices: c=V[me.loops[l].vertex_index].co; u[l].uv=(c[i],c[j])
    me.uv_layers.active_index=max(act,0); me.uv_layers[max(act,0)].active_render=True
def inner(o,me):
    """marks the faces seen from the seats: interior parts, lining, undersides of hatches, insides of doors"""
    lin={i for i,m in enumerate(me.materials) if m and m.name.startswith('Interior_')} if not o.name.startswith('Mast') else set(); pnt={i for i,m in enumerate(me.materials) if m and m.name.startswith('Paint')}
    lid=o.name.startswith(('Hatch_Lid','Hatch_Ring','WS_Turntable','FLW_Ring','Roof_Liner')); door=o.name.startswith('Door_'); al=o.name in INSIDE
    v=[int(al or p.material_index in lin or p.material_index in pnt and (lid and p.normal.z<-.3 or door and p.normal.x*p.center.x<0 and abs(p.normal.x)>.4)) for p in me.polygons]
    if any(v): me.attributes.new('cabin','INT','FACE').data.foreach_set('value',v)
def cabin(me):
    """interior faces get their own copy of the material: only that one is lit by the cabin's light probe"""
    a=me.attributes.get('cabin')
    if a is None: return
    v=[d.value for d in a.data]; me.attributes.remove(a)
    q=me.materials.find('Vehicle_Parts'); F=[p for p in me.polygons if v[p.index] and p.material_index==q and p.normal.z>.6 and p.center.z<.56] if q>=0 else []      # what boots stand on: more mud
    if F:
        me.materials.append(bpy.data.materials.get('Vehicle_Parts_Floor') or bpy.data.materials.new('Vehicle_Parts_Floor'))
        for p in F: p.material_index=len(me.materials)-1
    for m in ('Vehicle_Parts','Paint_Exterior'):
        q=me.materials.find(m); F=[p for p in me.polygons if v[p.index] and p.material_index==q] if q>=0 else []
        if not F: continue
        me.materials.append(bpy.data.materials.get(m+'_Int') or bpy.data.materials.new(m+'_Int')); i=len(me.materials)-1
        for p in F: p.material_index=i
def lod(name,objs,inv,arm,k,col):
    """one joined mesh per detail level, every part weighted 100 % to its bone"""
    drop=(0,.045,.16,.40)[k] if name not in('Fennek_MG3','Fennek_M2','Fennek_GMW','Fennek_MG5') else (0,.045,.10,.20)[k]; drop=min(drop,.22) if name.endswith('_Kit') else drop; ratio=((1,.5,.22,.10) if name in('Fennek_MG3','Fennek_M2','Fennek_GMW','Fennek_MG5') else (1,.5,.22,.30) if name=='Fennek_Wheel' else (1,1,.55,.45))[k]
    if k:
        for o in objs:
            for m in o.modifiers: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); new=[]
    for o in objs:
        if k and o.name in INSIDE and (diag[o.name]<.16 or o.name.startswith(FINE)): continue      # small interior parts are only seen from the seats
        if k and (diag[o.name]<drop or (k>1 and o.name.startswith(('Nuts','Bolt'))) or (k==3 and o.name.startswith('Tread')) or o.name.startswith('Tyre_Text')): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg); me.transform(inv@o.matrix_world)
        if (inv@o.matrix_world).determinant()<0: me.flip_normals()
        scheme(o,me); g_=o.name.split('_')[0]
        if g_ in GUNM:
            for i,m in enumerate(me.materials):
                if m and m.name.startswith('Gun_'): me.materials[i]=GUNM[g_]
        if k<2: inner(o,me)
        if not any(m and m.name in KEEPUV for m in me.materials):
            while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        n=O.new('tmp',me); col.objects.link(n)
        if arm: n.vertex_groups.new(name=bone(o)).add(range(len(me.vertices)),1,'REPLACE')
        new.append(n)
    for o in objs:
        for m in o.modifiers: m.show_viewport=True
    bpy.ops.object.select_all(action='DESELECT')
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active=new[0]; bpy.ops.object.join(); n=bpy.context.view_layer.objects.active; n.name='%s_LOD%d'%(name,k); n.data.name=n.name; me=n.data
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.dissolve_degenerate(b,dist=.0002,edges=b.edges); bmesh.ops.triangulate(b,faces=b.faces,ngon_method='EAR_CLIP'); b.to_mesh(me); b.free()
    if ratio<1:
        m=n.modifiers.new('d','DECIMATE'); m.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_area()<3e-7],context='FACES'); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); b.to_mesh(me); b.free()
    used={p.material_index for p in me.polygons}
    for i in reversed(range(len(me.materials))):
        if i not in used: me.materials.pop(index=i)
    uvbox(me); palette(me,name in('Fennek_FLW','Fennek_Turret','Fennek_Sensor','Fennek_Sensor_BAA2')); cabin(me)
    uv2(me)
    if k<2:                                               # crisp edges, smooth curves
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); m=n.modifiers.new('wn','WEIGHTED_NORMAL'); m.keep_sharp=True; bpy.ops.object.modifier_apply(modifier='wn')
    if arm: n.parent=arm; n.modifiers.new('Armature','ARMATURE').object=arm
    print('LOD',n.name,'tris',len(me.polygons),'mats',len(me.materials)); return n
def armature(name,bones,inv,col):
    a=O.new('Armature',bpy.data.armatures.new(name+'_Skeleton')); col.objects.link(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT')
    for b,p,m in bones:
        e=a.data.edit_bones.new(b); e.head=(0,0,0); e.tail=(0,.1,0); e.matrix=(inv@m).normalized(); e.length=.1; e.parent=a.data.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return a
def link(o,col,arm,b):
    m=o.matrix_world.copy(); col.objects.link(o)
    if arm: o.parent=arm; o.parent_type='BONE'; o.parent_bone=b; bpy.context.view_layer.update(); o.matrix_world=m
def collider(name,me,col,arm,b,usage,gm=SHEET):
    me.materials.clear(); me.materials.append(GM[gm]); 
    for p in me.polygons: p.material_index=0
    o=O.new(name,me); link(o,col,arm,b); o['usage']=usage; return o
def grab(names,inv,mods=False):
    """copy of the raw meshes in asset space"""
    b=bmesh.new()
    for n in names: me=O[n].data.copy(); me.transform(inv@O[n].matrix_world); b.from_mesh(me)
    return b
def hullof(b,x=9,y=(-9,9),z=(-9,9)):
    for co,no in(((x,0,0),(1,0,0)),((-x,0,0),(-1,0,0)),((0,y[0],0),(0,-1,0)),((0,y[1],0),(0,1,0)),((0,0,z[0]),(0,0,-1)),((0,0,z[1]),(0,0,1))): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    vs=[v.co.copy() for v in b.verts]; b.free(); b=bmesh.new()
    for v in vs: b.verts.new(v)
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=.012); r=bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=list({g for g in r['geom_interior']+r['geom_unused'] if isinstance(g,bmesh.types.BMVert)}),context='VERTS')
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me
def tri(b):
    bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.dissolve_degenerate(b,dist=.0005,edges=b.edges); bmesh.ops.triangulate(b,faces=b.faces); me=bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me
def ubx(name,c,s,col,arm,b,usage,gm=SHEET):
    b_=bmesh.new(); bmesh.ops.create_cube(b_,size=1); me=bpy.data.meshes.new(name); b_.to_mesh(me); b_.free(); me.transform(Matrix.Diagonal((*s,1)))
    me.materials.append(GM[gm]); o=O.new(name,me); o.location=c; bpy.context.view_layer.update(); o.matrix_world=Matrix.Translation(c); link(o,col,arm,b); o['usage']=usage; return o
# names Bohemia's sample car uses for its seats; get-in points face the vehicle
NAMES={'Seat_Driver':('driver_idle',0),'Seat_Left':('passengerl_idle',0),'Seat_Right':('passengerr_idle',0),'GetIn_L':('passengerl_getin',-90),'GetIn_R':('passengerr_getin',90)}
# fuel cap, exhaust and centre of mass are estimates
EXTRA=[('driver_getin',(-1.75,.55,0),-90),('v_light_FL',(-.80,2.61,.985),0),('v_light_FR',(.80,2.61,.985),0),('v_light_RL',(-1.03,-2.77,1.355),0),('v_light_RR',(1.03,-2.77,1.355),0),('v_light_interior',(0,.30,1.60),0),('v_fuel_cap',(-1.28,-1.20,1.10),0),('v_fx_exhaust',(.95,-2.78,.75),0),('COM_Fennek',(0,-.05,.95),0)]
def sockets(col,arm,inv,which):
    for p in PT:
        b=bone(p); a='GMW' if b=='w_root' else 'Turret' if b in tset else {'v_sensor_yaw':'Sensor','v_sensor_tilt':'Sensor','t_tripod':'Tripod','t_cable':'Cable','t_hook':'Hook'}.get(b,'Body')
        if p.name.startswith('Muzzle_') and b=='w_root': a={'Muzzle_Weapon':'GMW','Muzzle_MG3':'MG3','Muzzle_M2':'M2','Muzzle_MG5':'MG5'}[p.name]
        if p.name.startswith('FLW_'): a='FLW'
        if p.name.startswith('A2_'): a='A2_Kit'
        if a!=which: continue
        nm,rz=NAMES.get(p.name,('socket_'+p.name.lower(),None))
        if rz is not None: p.matrix_world=Matrix.Translation(p.matrix_world.translation)@Matrix.Rotation(math.radians(rz),4,'Z')
        if b=='w_root': nm='socket_muzzle_weapon'
        e=O.new(nm,None); e.empty_display_size=.1; e.matrix_world=inv@p.matrix_world; link(e,col,arm,b)
def save(col,name):
    import re                                              # Blender adds .001 to names used in an earlier file: free the plain name for this one
    for o in list(col.all_objects):
        b=re.sub(r'\.\d{3}$','',o.name)
        if b!=o.name:
            if b in O: O[b].name=b+'_used'
            o.name=b
    f=os.path.join(OUT,name+'.fbx'); os.makedirs(os.path.dirname(f),exist_ok=True); bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f,collection=col.name,global_scale=1.0,check_existing=False,use_selection=False,object_types={'MESH','OTHER','EMPTY','ARMATURE'},use_custom_props=True,add_leaf_bones=False,bake_anim=False)
    u=os.path.basename(os.path.expanduser('~')).encode(); d=open(f,'rb').read(); open(f,'wb').write(d.replace(b'Users\\'+u,b'Users\\'+b'x'*len(u)).replace(b'Users/'+u,b'Users/'+b'x'*len(u)))   # no user name in shared files
    print('FBX',name,round(os.path.getsize(f)/1e6,2),'MB')
I=Matrix(); by={k:[o for o in SRC if asset(o)==k] for k in('Body','Turret','GMW','MG3','M2','Sensor','Tripod','Cable','Hook','FLW','A1_Kit','A2_Kit','JFST_Kit','PI_Kit','Sensor_BAA2','Mast','MG5')}; by['JFST_Kit']+=[o for o in by['A1_Kit'] if not o.name.startswith('Rear_Camera')]; by['Wheel']=[o for o in SRC if bone(o)=='Wheel_FR']
def rename(col):                                          # each file has its own 'Armature'
    for o in col.objects:
        if o.type=='ARMATURE': o.name=col.name+'_Armature'
# body
C=coll('Fennek_Body'); A=armature('Fennek_Body',BODY,I,C)
for k in range(4): lod('Fennek_Body',by['Body'],I,A,k,C)
for n,x,y,z in(('Cabin',9,(-.85,.79),(.3,1.8)),('Rear_Upper',9,(-3,-.85),(1.19,1.8)),('Rear_Lower',.67,(-3,-.85),(.3,1.21)),('Front_Upper',9,(.79,3),(1.13,1.8)),('Front_Lower',.67,(.79,3),(.3,1.15))): collider('UCX_'+n,hullof(grab(['Hull'],I),x,y,z),C,A,'v_body','Vehicle')
collider('UTM_FG_Hull',tri(grab(['Hull'],I)),C,A,'v_body','FireGeo',ARMOUR)
for t in('Windscreen','SideL','SideR','SlitL','SlitR'): collider('UTM_FG_Glass_'+t,hullof(grab(['Glass_'+t,'Gasket_'+t],I)),C,A,'v_body','FireGeo',GLASS)      # the hull has holes there. Triangle meshes: the engine drops such thin UCX shapes
for t,b in(('L','v_door_l01'),('R','v_door_r01')): collider('UCX_FG_Door_'+t,hullof(grab(['Door_Leaf_'+t],I)),C,A,b,'FireGeo',ARMOUR)
for t,b in(('Driver','v_hatch_driver'),('Left','v_hatch_left')): collider('UCX_FG_Hatch_'+t,hullof(grab(['Hatch_Lid_'+t],I)),C,A,b,'FireGeo',ARMOUR)
for n,c,s,g in(('Engine',(0,-1.75,.98),(.75,1.0,.70),'engine_0B9EB7B9C8DCC6A5'),('Gearbox',(0,-1.05,.80),(.50,.32,.45),'differential_427C6C77966E41CB'),('Radiator',(.62,-1.70,1.42),(.62,1.2,.16),SHEET),('FuelTank',(-.55,-1.85,.95),(.26,.70,.45),'fuel_tank_2E934203697527B6'),('Battery',(-.55,-1.20,.95),(.22,.35,.24),'vehicle_battery_5D38201F93B9DE65'),('DriveShaft',(0,.2,.37),(.09,2.0,.045),'driveshaft_BAD01E74E21D5031'),('Differential',(0,1.44,.42),(.30,.26,.05),'differential_427C6C77966E41CB')): ubx('UCX_FG_'+n,c,s,C,A,'v_body','FireGeo',g)   # names the damage zones look up
ubx('BOXVOL_Cabin',(0,.445,1.13),(2.44,2.61,1.54),C,A,'v_body','Interior'); del O['BOXVOL_Cabin']['usage']; O['BOXVOL_Cabin'].data.materials.clear()      # tells the engine where the cabin is: without it the light probe does nothing. Must hold floor (.40), rear wall (-.82) and the undersides of the hatches, or they get the blue light of the sky
for n,x,y in(('l01',-1.06,1.44),('r01',1.06,1.44),('l02',-1.06,-1.44),('r02',1.06,-1.44)): ubx('UCX_MT_wheel_'+n,(x,y,.51),(.33,.70,1.0),C,A,'v_body','MineTrigger','rubber_tire_8F1BCCA995D7FA4B')
for n,p,r in EXTRA: e=O.new(n,None); e.empty_display_size=.1; e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(math.radians(r),4,'Z'); link(e,C,A,'v_body')
sockets(C,A,I,'Body'); save(C,'Fennek_Body'); rename(C)
C=coll('Fennek_Mast'); inv=W('Pivot_Mast_Lift').inverted()                    # box and tube, hang on the mast bone
for k in range(4): lod('Fennek_Mast',by['Mast'],inv,None,k,C)
collider('UCX_FG_Mast_Box',hullof(grab(['Mast_Box'],inv)),C,None,None,'FireGeo'); collider('UCX_FG_Mast_Tube',hullof(grab(['Mast_Tube_Inner'],inv)),C,None,None,'FireGeo'); save(C,'Fennek_Mast')
# turret, weapon, wheel: origin at their own mounting point
C=coll('Fennek_Turret'); inv=W('Pivot_WS_Yaw').inverted(); A=armature('Fennek_Turret',TUR,inv,C)
for k in range(4): lod('Fennek_Turret',by['Turret'],inv,A,k,C)
for n,src,b in(('Turntable',['WS_Turntable'],'v_turret_base'),('Column',['WS_Column'],'v_turret_base'),('Sight',['WS_Sight'],'v_turret_gun'),('Ammo_Box',['WS_Ammo_Box'],'v_turret_gun'),('Hatch_Gunner',['Hatch_Lid_Gunner'],'v_hatch_gunner')): collider('UCX_FG_'+n,hullof(grab(src,inv)),C,A,b,'FireGeo',ARMOUR if n in('Turntable','Hatch_Gunner') else SHEET)
sockets(C,A,inv,'Turret'); save(C,'Fennek_Turret'); rename(C)
C=coll('Fennek_GMW'); inv=W('Mount_Weapon').inverted(); A=armature('Fennek_GMW',GUN,inv,C)
for k in range(4): lod('Fennek_GMW',by['GMW'],inv,A,k,C)
for n,src in(('Receiver',['GMW_Receiver']),('Barrel',['GMW_Barrel'])): collider('UCX_FG_'+n,hullof(grab(src,inv)),C,A,'w_root','FireGeo')
sockets(C,A,inv,'GMW'); save(C,'Fennek_GMW'); rename(C)
for w in('MG3','M2','MG5'):
    C=coll('Fennek_'+w); A=armature('Fennek_'+w,GUN,inv,C)
    for k in range(4): lod('Fennek_'+w,by[w],inv,A,k,C)
    for n,src in(('Receiver',[w+'_Receiver']),('Barrel',[w+'_Barrel'])): collider('UCX_FG_'+n,hullof(grab(src,inv)),C,A,'w_root','FireGeo')
    sockets(C,A,inv,w); save(C,'Fennek_'+w); rename(C)
# 1A2: FLW 200 with six smoke launchers; what only one version carries hangs on the body as a kit
C=coll('Fennek_FLW'); inv=W('Pivot_WS_Yaw').inverted(); A=armature('Fennek_FLW',FLW,inv,C)
for k in range(4): lod('Fennek_FLW',by['FLW'],inv,A,k,C)
for n,src,b in(('Base',['FLW_Base_Plate'],'v_root'),('Station',['FLW_Body','FLW_Ammo_Left','FLW_Drive_Right','FLW_Turn_Ring'],'v_turret_base'),('Sight',['FLW_Sight'],'v_turret_gun'),('Hatch_Gunner',['FLW_Hatch_Lid_Gunner'],'v_hatch_gunner')): collider('UCX_FG_'+n,hullof(grab(src,inv)),C,A,b,'FireGeo',ARMOUR if n in('Base','Hatch_Gunner') else SHEET)
sockets(C,A,inv,'FLW'); save(C,'Fennek_FLW'); rename(C)
for w in('A1_Kit','A2_Kit','JFST_Kit','PI_Kit'):
    C=coll('Fennek_'+w)
    for k in range(4): lod('Fennek_'+w,by[w],I,None,k,C)
    sockets(C,None,I,w); save(C,'Fennek_'+w)
# sensor (on the mast or on the tripod), tripod, one metre of cable
for w,h,y in(('Sensor','Sensor_Head','Sensor_Yoke'),('Sensor_BAA2','BAA2_Head','BAA2_Arm')):
    n='Fennek_'+w; C=coll(n); inv=W('Pivot_Sensor_Yaw').inverted(); A=armature(n,SEN,inv,C)
    for k in range(4): lod(n,by[w],inv,A,k,C)
    collider('UCX_FG_Sensor',hullof(grab([h],inv)),C,A,'v_sensor_tilt','FireGeo'); collider('UCX_FG_Yoke',hullof(grab([y],inv)),C,A,'v_sensor_yaw','FireGeo'); sockets(C,A,inv,w); save(C,n); rename(C)
C=coll('Fennek_Tripod'); inv=W('Pivot_Tripod').inverted()
for k in range(4): lod('Fennek_Tripod',by['Tripod'],inv,None,k,C)
collider('UCX_FG_Tripod',hullof(grab(['Tripod_Leg_0','Tripod_Leg_1','Tripod_Leg_2','Tripod_Foot_0','Tripod_Foot_1','Tripod_Foot_2'],inv)),C,None,None,'FireGeo'); e=O.new('v_sensor_slot',None); e.empty_display_size=.1; e.matrix_world=inv@W('Mount_Tripod_Sensor'); C.objects.link(e); sockets(C,None,inv,'Tripod'); save(C,'Fennek_Tripod')
C=coll('Fennek_Cable'); inv=W('Pivot_CableSeg').inverted()
for k in range(2): lod('Fennek_Cable',by['Cable'],inv,None,k,C)
save(C,'Fennek_Cable')
C=coll('Fennek_Hook'); inv=W('Pivot_WinchHook').inverted()
for k in range(2): lod('Fennek_Hook',by['Hook'],inv,None,k,C)
save(C,'Fennek_Hook')
# camouflage cover: three attachments, the door pieces hang on the door bones
for n,src,m in(('Fennek_Cover','Cover_Body',I),('Fennek_Cover_Door_L','Cover_Door_L',W('Pivot_Door_L').inverted()),('Fennek_Cover_Door_R','Cover_Door_R',W('Pivot_Door_R').inverted())):
    C=coll(n)
    for k,r in enumerate((1,.45,.2,.08)):
        me=O[src].data.copy(); me.transform(m@O[src].matrix_world); o=O.new('%s_LOD%d'%(n,k),me); C.objects.link(o); me.name=o.name
        if r<1:
            q=o.modifiers.new('d','DECIMATE'); q.ratio=r; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_area()<3e-7],context='FACES'); b.to_mesh(o.data); b.free(); uvbox(o.data)
        for l in o.data.uv_layers['UVMap'].data: l.uv=(l.uv[0]*2,l.uv[1]*2)          # 2 m per tile
        print('LOD',o.name,'tris',len(o.data.polygons),'mats',1)
    save(C,n)
# window covers: one attachment for all five panes, all of them sit on the hull
C=coll('Fennek_Window_Covers')
for k,r in enumerate((1,.5,.25,.12)):
    me=O['Cover_Windows'].data.copy(); me.transform(O['Cover_Windows'].matrix_world); o=O.new('Fennek_Window_Covers_LOD%d'%k,me); C.objects.link(o); me.name=o.name
    b=bmesh.new(); b.from_mesh(me)
    if k>1: bmesh.ops.delete(b,geom=[f for f in b.faces if me.materials[f.material_index].name=='Steel'],context='FACES')
    b.to_mesh(me); b.free()
    if r<1: q=o.modifiers.new('d','DECIMATE'); q.ratio=r; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_area()<3e-7],context='FACES'); b.to_mesh(o.data); b.free(); uvbox(o.data); palette(o.data,True); uv2(o.data)
    print('LOD',o.name,'tris',len(o.data.polygons),'mats',[m.name for m in o.data.materials])
save(C,'Fennek_Window_Covers')
C=coll('Fennek_BMS_Screen'); me=O['Screen_BMS_View'].data.copy(); me.transform(O['Screen_BMS_View'].matrix_world); o=O.new('Fennek_BMS_Screen_LOD0',me); C.objects.link(o); me.name=o.name; uv2(me); save(C,'Fennek_BMS_Screen')
# live pictures on the consoles, 0.8 mm in front of the printed ones; their material is the render target of the driver's screen, but these are not mirrored
for n_,q in(('Sensor','Screen_Thermal_View'),('Weapon','Screen_Weapon_View')):
    C=coll('Fennek_%s_Screen'%n_); q=O[q]; me=q.data.copy(); me.transform(q.matrix_world@Matrix.Translation((0,-.0008,0))); me.materials.clear(); me.materials.append(bpy.data.materials['Screen_Rear']); o=O.new('Fennek_%s_Screen_LOD0'%n_,me); C.objects.link(o); me.name=o.name; uv2(me); save(C,'Fennek_%s_Screen'%n_)
C=coll('Fennek_Wheel'); inv=W('Wheel_FR').inverted()
for k in range(4): lod('Fennek_Wheel',by['Wheel'],inv,None,k,C)
TY='rubber_tire_4mm_min_C2BF4F9689827271'; collider('UCX_VC_Wheel',hullof(grab(['Tyre_FR'],inv)),C,None,None,'VehicleComplex',TY); collider('UCX_FG_Wheel',hullof(grab(['Tyre_FR'],inv)),C,None,None,'FireGeo',TY); save(C,'Fennek_Wheel')
# burnt-out wreck: no glass, tyres, mirrors, antennas or soft parts; sits on its rims
NOWRECK=os.environ.get('NO_WRECKS')      # look-only changes: the old wreck files stay
WM=bpy.data.materials.new('Wreck_Burnt'); GONE=('Glass','Gasket','Mirror','Antenna','Tyre','Tread','Seat','Pouch','Door_Bag','Door_Foam','Net_Bag','Tray_','Air_Line','Console_Co','Radio_Cord','Wiper','Marker','Headlight_Lens','Lamp_','Side_Turn','Rear_Lens','Arch_Brush','Mudflap','Mark_','Chain_','Wire_Loop','Screen','Dash_Switch','Dash_Knob','Dash_Rocker','Bolt','Lens','Roof_Cable','JF_UHF_R','JF_UHF_S','JF_XWing','JF_Strap','PI_Strap','PI_Cushion','WS_Cable','WS_Bellows','Hose')
WRECK=lambda *SETS:[o for o in SRC if asset(o) in('Body',*SETS) and not o.name.startswith(GONE) and diag[o.name]>.03]+[o for o in SRC if bone(o).startswith('Wheel_') and not o.name.startswith(GONE)]
for n,ax,a in(('Pivot_Door_L',2,-38),('Pivot_Hatch_Driver',0,70),('Pivot_Hatch_Left',0,95),('Pivot_WS_Yaw',2,-28),('Pivot_WS_Elevation',0,-8),('Pivot_FLW_Yaw',2,-28),('Pivot_FLW_Elevation',0,-8),('Pivot_Sensor_Yaw',2,65),('Pivot_Sensor_Tilt',0,18)): O[n].rotation_euler[ax]+=math.radians(a)
bpy.context.view_layer.update(); DN=Matrix.Translation((0,0,-.235))@Matrix.Rotation(math.radians(1.6),4,'Y')
for wn,WR in() if NOWRECK else (('Fennek_Wreck',WRECK('Turret','A1_Kit','Sensor','Mast')),('Fennek_Wreck_A2',WRECK('FLW','A2_Kit','Sensor','Mast')),('Fennek_Wreck_JFST',WRECK('Turret','A1_Kit','JFST_Kit','Sensor_BAA2','Mast')),('Fennek_Wreck_PI',WRECK('Turret','A1_Kit','PI_Kit')),('Fennek_Wreck_PIA2',WRECK('FLW','A2_Kit','PI_Kit'))):
    C=coll(wn)
    for k in range(4):
        n=lod(wn,WR,DN,None,k,C); n.data.materials.clear(); n.data.materials.append(WM)
        for p in n.data.polygons: p.material_index=0
        uvbox(n.data)
    for n,x,y,z in(('Cabin',9,(-.85,.79),(.3,1.8)),('Rear',9,(-3,-.85),(.3,1.8)),('Front',9,(.79,3),(.3,1.8))): collider('UCX_'+n,hullof(grab(['Hull'],DN),x,y,(z[0]-.235,z[1])),C,None,None,'Vehicle')
    collider('UTM_FG_Hull_Wreck',tri(grab(['Hull'],DN)),C,None,None,'FireGeo',ARMOUR); save(C,wn)
# one glowing surface per lamp, 1.5 mm in front of the unlit lens on the body
LIGHTS={'Fog':['Rear_FogLens'],'Convoy':['Convoy_Cross']}
for t in 'LR': LIGHTS.update({'Head_'+t:['Headlight_Lens_'+t],'Park_'+t:['Lamp_Park_'+t],'Indicator_F'+t:['Lamp_Turn_'+t,'Side_Turn_'+t],'Indicator_R'+t:['Rear_Lens_%s_0'%t],'Rear_'+t:['Rear_Lens_%s_1'%t],'Reverse_'+t:['Rear_Lens_%s_2'%t]})
for n,src in LIGHTS.items():
    C=coll('Fennek_Light_'+n); b=grab(src,I); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.normal_update()
    for v in b.verts: v.co+=v.normal*.0015
    me=bpy.data.meshes.new('l'); bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(O[src[0]].data.materials[0]); uvbox(me); o=O.new('Fennek_Light_'+n+'_LOD0',me); palette(me); C.objects.link(o)
    # hit box and repair point on the first lens; the game's lamp prefab needs both
    lens=grab(src[:1],I); lo,hi=[Vector([f(v.co[i] for v in lens.verts) for i in range(3)]) for f in(min,max)]; lens.free(); c=(lo+hi)/2
    ubx('UBX_FG_Light',c,[max(d,.02) for d in hi-lo],C,None,None,'FireGeo','glass_4mm_979682359EDD197C')
    e=O.new('interaction_point',None); e.empty_display_size=.1; e.matrix_world=Matrix.Translation(c); C.objects.link(e); save(C,'Lights/Fennek_Light_'+n)
# keep only the export collections in the working file
for o in list(O):
    if not any(c.name.startswith(('Fennek_Body','Fennek_Turret','Fennek_GMW','Fennek_Wheel','Fennek_Light','Fennek_MG3','Fennek_MG5','Fennek_M2','Fennek_Mast','Fennek_JFST','Fennek_PI','Fennek_Cover','Fennek_Window','Fennek_BMS','Fennek_Weapon_Screen','Fennek_Wreck','Fennek_Sensor','Fennek_Tripod','Fennek_Cable','Fennek_Hook','Fennek_FLW','Fennek_A1_Kit','Fennek_A2_Kit')) for c in o.users_collection): O.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'fennek_export.blend'))
