"""BoSA ground sensor station (refs/37): three hinged housings, infrared head on a pole, microphone, whip antenna, cable drum, geophone.
Own small file, independent of the vehicle. Metres, origin on the ground at the hinge line, +Y = direction of the infrared head. Sizes are estimates from the photo (scale: 95 mm foam ball, ball head).
Run: blender -b --factory-startup -P build_bosa.py [-- preview.png [cam x y z] [target x y z] [lens]]   -> fennek_bosa.blend"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
exec(compile(open(os.path.join(H,'build_fennek_detail.py'),encoding='utf-8').read().split('# ---- hull ----')[0],'d','exec'))
_s=open(os.path.join(H,'build_fennek_detail.py'),encoding='utf-8').read(); exec('\n'.join(_s[_s.index('def prof('):].split('\n',2)[:2]))
_g=open(os.path.join(H,'fennek_guns.py'),encoding='utf-8').read(); exec(_g[_g.index('gmat='):_g.index('Z0=GZ')])
import bmesh; from mathutils import Matrix; O=bpy.data.objects; bpy.data.materials.remove(GREEN)
PG=mat('Paint_Green',(.045,.066,.028),.6); PO=GP; GR=CG; LN=mat('Lens_Glass',(.02,.03,.04),.08); L_,W_,H_=.270,.130,.170; D=math.radians

def plan(name,pts,z0,z1,m,bevel=.004,cut=None):
    """outline seen from above, extruded; cut = (x,y,size x,size y,depth) pocket in the top"""
    k=len(pts); o=mesh(name,[(x,y,z) for z in(z0,z1) for x,y in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
    if cut:
        x,y,a,b,d=cut; c=box('cutter',(x,y,z1),(a,b,2*d),m,0); q=o.modifiers.new('c','BOOLEAN'); q.object=c; q.solver='EXACT'; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; O.remove(c)
    if bevel: q=o.modifiers.new('Bevel','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def group(n,loc,ang=0):
    e=O.new(n,None); col.objects.link(e); e.location=loc; e.rotation_euler=(0,0,ang); return e
def under(e,pre):
    """parts were modelled around 0,0,0: hang them on the empty"""
    for o in O:
        if o.type=='MESH' and o.name.startswith(pre): o.parent=e; o.matrix_parent_inverse=Matrix()
S=.0045                                                     # gap between lid and housing
def housing(p,pts,cut=None):
    z=.146; plan(p+'Body',pts,.006,z,PG); c=(sum(x for x,_ in pts)/len(pts),sum(y for _,y in pts)/len(pts)); inn=[(c[0]+(x-c[0])*.975,c[1]+(y-c[1])*.975) for x,y in pts]
    plan(p+'Seal',inn,z-.002,z+.004,PO,0); plan(p+'Lid',pts,z+.0025,H_,PG,.004,cut)
    for i,(x,y) in enumerate(inn): cyl(p+'Foot_%d'%i,.009,.008,'z',(c[0]+(x-c[0])*.86,c[1]+(y-c[1])*.86,.004),PO,12)

# ==== front housing: handle, microphone, antenna, connectors ====
housing('BoSA_A_',[(-.075,.002),(.075,.002),(.075,L_+.002),(-.075,L_+.002)])
y=L_-.014
for i in(-1,1):
    prof('BoSA_A_HandleArm_%d'%(i+1),i*.058-.003,i*.058+.003,[(y-.022,H_),(y+.012,H_),(y+.022,H_+.010),(y+.022,H_+.026),(y+.008,H_+.026)],GB,.001)
    for q in range(2): screw('BoSA_A_HandleScrew_%d_%d'%(i+1,q),(i*(.0613),y+.004+.010*q,H_+.008+.008*q),(i,0,0),.0028)
cyl('BoSA_A_Handle',.0085,.112,'x',(0,y+.015,H_+.019),GB,16)
for i in(-1,1):                                             # corner latches with two screws
    box('BoSA_A_Latch_%d'%(i+1),(i*.0765,L_-.013,.112),(.006,.026,.034),GB,.0015); box('BoSA_A_LatchF_%d'%(i+1),(i*.066,L_+.0035,.112),(.022,.006,.034),GB,.0015)
    for q in(-1,1): screw('BoSA_A_LatchScrew_%d_%d'%(i+1,q+1),(i*.0795,L_-.013,.112+q*.009),(i,0,0),.0032)
for i in(-1,1):                                             # hinges at the rear corners
    for q,z in enumerate((.030,.120)):
        for t in range(3): cyl('BoSA_A_Hinge_%d_%d_%d'%(i+1,q,t),.0055,.0105,'z',(i*.0785,-.002,z-.0115+.0115*t),GB if t==1 else PG,12)
        box('BoSA_A_HingeLeaf_%d_%d'%(i+1,q),(i*.0763,.014,z),(.0025,.026,.034),PG,.0005)
        for t in(-1,1): screw('BoSA_A_HingeScrew_%d_%d_%d'%(i+1,q,t+1),(i*.0776,.018,z+t*.010),(i,0,0),.0024)
def conn(n,p,d,l=.030,r=.0115): return plug('BoSA_'+n,p,d,r,l,GS)
conn('A_ConnMic',(-.030,.168,H_),(0,0,1),.030); conn('A_ConnAnt',(.034,.052,H_),(0,0,1),.012,.014); conn('A_ConnIR',(.048,.140,H_),(0,0,1),.026,.013); conn('A_ConnF0',(-.030,L_+.002,.060),(0,1,0),.026); conn('A_ConnF1',(.026,L_+.002,.036),(0,1,0),.026)
for x,y_,r in((-.030,.168,.021),(.034,.052,.024),(.048,.140,.020)): lathe('BoSA_A_Rim_%d'%(y_*1000),[(r,0),(r,.002),(r-.004,.002),(r-.006,-.001)],'z',(x,y_,H_-.0005),GB,24,caps=False)

# ==== the two rear housings: outer face continues the side of the front housing when folded ====
OUT=[(0,0),(0,-L_),(W_,-L_),(W_,-.066),(.052,0)]
for t,s in(('B',1),('C',-1)):                               # B = left, carries the pole; modelled with the hinge at 0,0 and the body towards the middle
    P='BoSA_%s_'%t; pts=[(s*x,y_-.004) for x,y_ in OUT]; cx=s*.066; housing(P,pts if s>0 else pts[::-1],(cx,-.135,.060,.054,.013))
    lathe(P+'Knob',[(0,0),(.0145,0),(.0145,.0115),(.0125,.0135),(0,.0135)],'z',(cx,-.135,H_-.013),PG,24); box(P+'KnobSlot',(cx,-.135,H_+.0006),(.022,.0028,.0012),GB,0,rot=(0,0,D(20)))
    box(P+'EndFrame',(s*.066,-L_-.006,.098),(.060,.006,.046),PG,.0015); box(P+'EndCap',(s*.066,-L_-.010,.098),(.034,.008,.026),PO,.003)
    for i in(-1,1):
        for q in(-1,1): screw(P+'EndScrew_%d_%d'%(i+1,q+1),(s*.066+i*.025,-L_-.009,.098+q*.018),(0,-1,0),.0024)
    for q,z in enumerate((.030,.120)): box(P+'HingeLeaf_%d'%q,(-s*.0012,-.018,z),(.0025,.026,.034),PG,.0005)

# ==== infrared head on the pole, stands on the bevelled corner of B ====
POLE=(-.030,-.052); px,py=0,0; z=H_                         # local: pole at 0,0
lathe('BoSA_I_Collar',[(.0165,0),(.0165,.006),(.0150,.008),(.0150,.034),(.0165,.036),(.0165,.040),(.0125,.042)],'z',(0,0,z),PG,20); cyl('BoSA_I_Pole',.0125,.215,'z',(0,0,z+.125),PG,20); lathe('BoSA_I_PoleRing',[(.0125,0),(.0140,.001),(.0140,.004),(.0125,.005)],'z',(0,0,z+.075),PG,20,caps=False)
h=z+.228
lathe('BoSA_I_BallHead',[(.0165,0),(.0205,.004),(.0205,.030),(.0195,.040),(.0150,.049),(.0095,.053),(.0095,.050)],'z',(0,0,h),GB,28,caps=False); lathe('BoSA_I_Ball',[(0,.040),(.010,.044),(.0125,.052),(.0095,.060),(.0060,.064),(.0060,.074)],'z',(0,0,h),GS,18); lathe('BoSA_I_Plate',[(.008,.072),(.0205,.073),(.0205,.081),(.013,.083),(.013,.090),(0,.090)],'z',(0,0,h),GB,28)
ribbed('BoSA_I_Knob',(-.027,0,h+.018),.0105,.016,9,GB,'x'); ribbed('BoSA_I_Knob2',(.0,.026,h+.012),.0065,.012,7,GB,'y')
b=h+.090                                                    # lower box
sect('BoSA_I_Low',-.052,.060,[(-.040,b+.004),(-.034,b),(.034,b),(.040,b+.004),(.040,b+.050),(-.040,b+.050)],PG,.002); box('BoSA_I_LowFront',(0,.0615,b+.027),(.066,.004,.036),GB,.001)
for i in(-1,1): lathe('BoSA_I_LowEye_%d'%(i+1),[(.0125,0),(.0125,.004),(.0100,.004),(.0100,.001),(0,.0015)],'y',(i*.018,.063,b+.027),GB,20); cyl('BoSA_I_LowLens_%d'%(i+1),.0098,.001,'y',(i*.018,.0652,b+.027),LN,18)
box('BoSA_I_Gap',(0,-.004,b+.053),(.060,.090,.008),GB,.001)
u=b+.056                                                    # upper box with the hood
prof('BoSA_I_Head',-.047,.047,[(-.062,u),(.028,u),(.028,u+.098),(-.004,u+.116),(-.056,u+.119),(-.062,u+.112)],PG,.003)
arc=[(.122*math.cos(D(a))+.018,u+.088-.082*math.sin(D(a))) for a in range(0,91,9)]
for i in(-1,1): prof('BoSA_I_HoodSide_%d'%(i+1),*sorted((i*.0475,i*.0505)),[(.140,u+.102)]+arc+[(-.018,u+.006),(-.018,u+.060),(.012,u+.102)],PG,.0006); [screw('BoSA_I_HoodScrew_%d_%d'%(i+1,q),(i*.0505,yy,u+zz),(i,0,0),.0030) for q,(yy,zz) in enumerate(((.000,.020),(.000,.052),(.020,.094)))]
prof('BoSA_I_HoodTop',-.0505,.0505,[(.012,u+.102),(.140,u+.102),(.140,u+.105),(.012,u+.105)],PG,.0006)
box('BoSA_I_Mask',(0,.029,u+.050),(.084,.003,.080),GB,.001); lathe('BoSA_I_Bezel',[(.034,0),(.034,.006),(.030,.008),(.028,.002),(0,.002)],'y',(0,.030,u+.052),GB,32); cyl('BoSA_I_Lens',.0275,.001,'y',(0,.0335,u+.052),LN,28); prof('BoSA_I_Sight',-.003,.003,[(-.058,u+.117),(-.046,u+.117),(-.050,u+.126),(-.058,u+.128)],PG,.0008)
for n,z_ in(('Up',u+.045),('Low',b+.027)): conn('I_Conn'+n,(0,-.062 if n=='Up' else -.052,z_),(0,-1,0),.036,.0125); tube('BoSA_I_Boot'+n,fillet([(0,-.094 if n=='Up' else -.084,z_),(0,-.125,z_),(0,-.135,z_-.045)],.018),.0088,GP,10)
for k,(x,yy,z_,l) in enumerate(((.016,-.046,b,.030),(-.012,-.042,b,.050))):      # caps on little chains
    tube('BoSA_I_Chain_%d'%k,[(x,yy,z_),(x+.002,yy-.002,z_-l*.5),(x,yy-.001,z_-l)],.0014,GS,5); lathe('BoSA_I_Cap_%d'%k,[(0,0),(.008,-.001),(.0095,-.004),(.0095,-.016),(.0085,-.016),(.0085,-.004),(0,-.004)],'z',(x,yy,z_-l),GS,14,rot=(D(12*k-5),D(8),0))
for k,l in enumerate((.105,.135)):
    tube('BoSA_I_Cord_%d'%k,[(.004-.008*k,-.080,u+.032),(.006-.012*k,-.084,u-.01),(.004-.010*k,-.082,u+.03-l)],.0012,GR,5); lathe('BoSA_I_CapB_%d'%k,[(0,0),(.0095,-.001),(.011,-.004),(.011,-.018),(.0095,-.018),(.0095,-.004),(0,-.004)],'z',(.004-.010*k,-.082,u+.03-l),GS,14,rot=(D(18-30*k),0,0))

# ==== microphone, antenna: loose parts, only when set up ====
mx,my=-.030,.168; lathe('BoSA_M_Stem',[(.0085,.026),(.0075,.030),(.0075,.095),(.0060,.097),(.0060,.120)],'z',(mx,my,H_),GP,16)
import random; random.seed(3); n_=20; ball=lathe('BoSA_M_Foam',[(.0475*math.sin(math.pi*i/n_) if 0<i<n_ else 0,-.0475*math.cos(math.pi*i/n_)) for i in range(n_+1)],'z',(mx,my,H_+.128),GP,32)
for v in ball.data.vertices: v.co*=1+random.uniform(-.018,.012)
ax_,ay=.034,.052; lathe('BoSA_M_AntBase',[(.0105,.008),(.0105,.018),(.0080,.021),(.0080,.075),(.0070,.078)],'z',(ax_,ay,H_),GB,14,caps=False); lathe('BoSA_M_Antenna',[(.0070,.074),(.0062,.40),(.0045,.72),(.0030,1.0),(.0045,1.002),(.0045,1.010),(0,1.012)],'z',(ax_,ay,H_),GP,10)

# ==== on the ground: T piece with stub, geophone, cables, drum ====
G=.0062; T_=Vector((-.055,.405,.034)); box('BoSA_G_Tee',tuple(T_),(.050,.034,.034),GB,.002)
conn('G_TeeA',tuple(T_+Vector((.025,0,0))),(1,0,0),.034,.0125); conn('G_TeeB',tuple(T_+Vector((-.012,-.017,.0))),(-.2,-1,0),.034,.0125); conn('G_TeeC',tuple(T_+Vector((-.025,.0,.004))),(-1,.25,0),.030,.0125)
lathe('BoSA_G_StubBase',[(.0095,0),(.0095,.020),(.0075,.022)],'z',tuple(T_+Vector((-.010,.004,.017))),GS,14); lathe('BoSA_G_Stub',[(.0070,.018),(.0072,.110),(.0060,.112),(.0060,.119),(.0072,.121),(.0072,.134),(0,.134)],'z',tuple(T_+Vector((-.010,.004,.017))),GP,14)
def spline(pts,n=7):
    P=[Vector(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; r=[]
    for a,b_,c,d in zip(P,P[1:],P[2:],P[3:]): r+=[.5*(2*b_+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t*t*t) for t in(i/n for i in range(n))]
    return r+[P[-2]]
cable=lambda n,pts,r=.0052,m=GR,k=7: tube('BoSA_G_'+n,[Vector((p.x,p.y,max(p.z,G))) for p in spline(pts,k)],r,m,8)
GP_=Vector((-.300,.560,0))                                   # geophone, spike in the ground
cable('CableTee',[tuple(T_+Vector((.058,0,0))),(.040,.402,.030),(.052,.365,.030),(.034,.325,.034),(.026,.300,.036)]); cable('CableMain',[(-.030,.298,.060),(-.032,.330,.052),(-.056,.340,.036),tuple(T_+Vector((-.020,-.052,0)))])
cable('CableGeo',[tuple(T_+Vector((-.055,.0075,.004))),(-.165,.420,.010),(-.235,.380,G),(-.330,.420,G),(-.350,.520,G),(-.270,.640,G),(-.175,.585,G),(-.200,.500,G),(-.262,.520,.030),tuple(GP_+Vector((.020,-.012,.060)))])
lathe('BoSA_G_Geo',[(0,-.045),(.0028,-.030),(.0060,.004),(.0110,.010),(.0165,.014),(.0165,.060),(.0190,.062),(.0190,.076),(.0160,.080),(0,.082)],'z',tuple(GP_),GR,18); lathe('BoSA_G_GeoSpike',[(0,-.045),(.0030,-.030),(.0064,.004),(.0064,.010)],'z',tuple(GP_),GS,10); lathe('BoSA_G_GeoBand',[(.0194,.064),(.0194,.068)],'z',tuple(GP_),GT,18,caps=False); cyl('BoSA_G_GeoPlug',.0070,.026,'x',tuple(GP_+Vector((.022,0,.060))),GP,10,rot=(0,D(-15),D(-30)))
DR=Vector((.215,.170,0))                                     # drum lies flat beside the front housing
for k,z_ in enumerate((.008,.050)):
    lathe('BoSA_G_DrumRim_%d'%k,[(.064,-.002),(.074,-.002),(.074,.002),(.064,.002),(.064,-.002)],'z',tuple(DR+Vector((0,0,z_))),PG,36,caps=False); lathe('BoSA_G_DrumHub_%d'%k,[(.012,-.002),(.026,-.002),(.026,.002),(.012,.002),(.012,-.002)],'z',tuple(DR+Vector((0,0,z_))),PG,24,caps=False)
    for q in range(6): a=q*math.pi/3; box('BoSA_G_DrumWeb_%d_%d'%(k,q),tuple(DR+Vector((.045*math.cos(a),.045*math.sin(a),z_))),(.044,.020,.004),PG,0,rot=(0,0,a))
prof_=[(.024,.012)]
for q in range(4): prof_+=[(.056,.012+.009*q+.001),(.061,.012+.009*(q+.5)),(.056,.012+.009*(q+1)-.001)]
lathe('BoSA_G_DrumCoil',prof_+[(.024,.048)],'z',tuple(DR),GR,28); cyl('BoSA_G_DrumAxis',.012,.056,'z',tuple(DR+Vector((0,0,.029))),GB,16)
cable('CableDrum',[tuple(DR+Vector((-.055,.030,.030))),(.130,.250,.018),(.112,.330,G),(.170,.400,G),(.255,.360,G),(.240,.300,G),(.150,.330,.012),(.070,.330,.026),(.026,.302,.036)])

# ==== assemble: rear housings splayed 35 degrees; packed: folded against the front housing ====
SPLAY=D(35); eA=group('BoSA_FRONT',(0,0,0)); eB=group('BoSA_LEFT',(-.0785,-.002,0),-SPLAY); eC=group('BoSA_RIGHT',(.0785,-.002,0),SPLAY)
under(eA,'BoSA_A_'); under(eB,'BoSA_B_'); under(eC,'BoSA_C_'); under(eA,'BoSA_M_'); under(eA,'BoSA_G_')
bpy.context.view_layer.update(); pw=eB.matrix_world@Vector((.050,-.050,0)); eI=group('BoSA_HEAD',(pw.x,pw.y,0)); under(eI,'BoSA_I_')
# the two cables from the head: down behind the pole, round it and into the front housing
bpy.context.view_layer.update(); s_=lambda x,yy,z_: eI.matrix_world@Vector((x,yy,z_)); e_=Vector((.048,.140,H_))
for k,z_ in enumerate((u+.045,b+.027)):
    d=.010*k; q=[s_(0,-.135,z_-.045),s_(.004,-.146,z_-.120),s_(.030+d,-.130+d,h-.060-d),s_(.085+d,-.060,H_+.075-d),(.105-d,.030,H_+.066-d),(.092-d,.110,H_+.100),(.060-d,.142,H_+.098-d),(.049-.004*k,.141,H_+.060)]
    tube('BoSA_W_Cable_%d'%k,spline(q,8),.0056,GR,9)
tube('BoSA_W_Boot',[(.047,.141,H_+.076),(.048,.140,H_+.050),(.048,.140,H_+.020)],.0125,GP,12)
bpy.context.view_layer.update(); print('BOSA parts',sum(o.type=='MESH' for o in O))

# ==== unwrap everything onto one sheet, then keep it as a file for bake_guns.py and export_bosa.py ====
if not A or A[0]=='uv':
    dg=bpy.context.evaluated_depsgraph_get(); M=sorted((o for o in O if o.type=='MESH' and o.name.startswith('BoSA_')),key=lambda o:o.name); bpy.ops.object.select_all(action='DESELECT')
    for o in M:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg); o.modifiers.clear(); o.data=me; me.name=o.name
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UVMap'); o.select_set(True)
    bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=D(60),island_margin=0,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0015); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'fennek_bosa.blend')); sys.path.insert(0,H); import no_user_name; no_user_name.clean(os.path.join(H,'fennek_bosa.blend')); print('BOSA SAVED'); sys.exit()
box('Ground',(0,.1,-.005),(6,6,.01),mat('Floor',(.18,.17,.14)),0); dg=bpy.context.evaluated_depsgraph_get(); t=0
for o in O:
    if o.type=='MESH' and o.name!='Ground': me=o.evaluated_get(dg).data; me.calc_loop_triangles(); t+=len(me.loop_triangles)
print('TRIS',t); v=[float(x) for x in A[1:]]; c=Vector(v[:3] or (-1.05,.25,.72)); t=Vector(v[3:6] or (0,.06,.27))
cam=O.new('c',bpy.data.cameras.new('c')); col.objects.link(cam); cam.location=c; cam.rotation_euler=(t-c).to_track_quat('-Z','Y').to_euler(); cam.data.lens=v[6] if len(v)>6 else 40; cam.data.clip_start=.01; sc.camera=cam
for n,e,r in(('s',3.2,(50,0,-60)),('f',1.0,(60,0,60))): l=O.new(n,bpy.data.lights.new(n,'SUN')); l.data.energy=e; l.data.angle=.1; l.rotation_euler=[D(q) for q in r]; col.objects.link(l)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24; sc.render.resolution_x=1400; sc.render.resolution_y=930; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.8
sc.render.filepath=os.path.abspath(A[0]); bpy.ops.render.render(write_still=True); print('PREVIEW DONE')
