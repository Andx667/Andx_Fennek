"""Stage 2: Fennek with crew compartment, real openings, moving parts on pivots and a rough interior.
Runs the geometry of build_fennek_detail.py, then reworks it. Writes fennek_functional.blend (fennek_detail.blend is not touched).
Run: blender -b --factory-startup -P build_fennek_functional.py"""
import os
_h=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(_h,'build_fennek_detail.py'),encoding='utf-8').read().split('# ---- report ----')[0],'build_fennek_detail.py','exec'))
import bmesh
from mathutils.bvhtree import BVHTree
O=bpy.data.objects
INT=bpy.data.collections.new('Interior'); PIV=bpy.data.collections.new('Pivots'); PTS=bpy.data.collections.new('Points')
for c in(INT,PIV,PTS): sc.collection.children.link(c)
WALL=.055; Y0=-.82; FLOOR=.40; ELMAX=25
INNER=mat('Interior_Paint',(.42,.45,.40)); SEAT=mat('Seat_Fabric',(.05,.055,.045)); SCREEN=mat('Screen',(.02,.05,.06),.2)
LENS=mat('Lens_Glass',(.02,.035,.04),.12)
b=next(n for n in GLASS.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value=.35; GLASS.diffuse_color=(.02,.035,.04,.35)
for o in O:                                             # only real windows are see-through
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==GLASS and not o.name.startswith('Glass_'): o.data.materials[0]=LENS

# ---- German recon roof (refs/EXTRA_SOURCES.md): turntable with hatch and 1530, rising mast box ----
for o in list(O):
    if o.name.startswith(('WS_','Bolt_WS','Roof_Smoke_','Mast_','Sensor_','Lens_')) or o.name.endswith('_Driver'): O.remove(o)
hatch('Driver',0,1.00,.30,.255,1.742)
DH=math.radians(-55); DK=.92; _R=__import__('mathutils').Matrix.Translation((0,1.0,0))@__import__('mathutils').Matrix.Rotation(DH,4,'Z')@__import__('mathutils').Matrix.Translation((0,-1.0,0))
bpy.context.view_layer.update()                          # driver's hinge sits diagonally at the rear left (photo 07)
for o in O:
    if o.name.endswith('_Driver'): o.matrix_world=_R@o.matrix_world
for o in O:
    if o.name.endswith('_Commander'): o.name=o.name.replace('_Commander','_Left')
tx,ty,TR,TT=.50,.14,.415,1.805                           # turntable centre, radius, top
hatch('Gunner',tx,ty-.200,.225,.205,TT-.004)
lathe('WS_Turntable',[(0,1.70),(.345,1.70),(.345,1.738),(TR,1.738),(TR,TT-.012),(TR-.012,TT),(0,TT)],'z',(tx,ty,0),GREEN,56)
_c=cyl('cut',.19,.4,'z',(0,0,0),GREEN,36); _c.data.transform(__import__('mathutils').Matrix.Translation((0,-.200,1.75))); _c.location=(tx,ty,0); bpy.context.view_layer.update()
_m=O['WS_Turntable'].modifiers.new('b','BOOLEAN'); _m.object=_c; _m.operation='DIFFERENCE'; _m.solver='EXACT'; bpy.context.view_layer.objects.active=O['WS_Turntable']; bpy.ops.object.modifier_apply(modifier='b'); O.remove(_c)
O['WS_Turntable'].data.set_sharp_from_angle(angle=math.radians(30))
for i in range(4): cyl('WS_Rod_%d'%i,.012,.17,'z',(tx-.33,ty-.20+.075*i,TT+.08),DARK,8)
cy=ty+.25                                                # column centre
box('WS_Foot',(tx,cy,TT+.010),(.30,.29,.022),GREEN,.004); prof('WS_Column',tx-.085,tx+.085,[(cy-.135,TT),(cy+.135,TT),(cy+.115,1.975),(cy-.06,1.975)],GREEN)
for i in range(8): bolt('Bolt_WS_%d'%i,(tx+(-.135 if i%2 else .135),cy-.12+.08*(i//2),TT+.021),(0,0,1),.010)
lathe('WS_Bellows',[(0,0)]+[(.034 if q%2 else .024,.018*q) for q in range(9)]+[(.024,.155),(0,.155)],'z',(tx-.02,cy-.175,TT),BLACK,14)
box('WS_Peri_Box',(tx+.175,cy+.02,TT+.045),(.15,.12,.09),GREEN,.006); box('WS_Peri_Window',(tx+.175,cy+.082,TT+.047),(.125,.006,.062),LENS,.002)
TZ,TY=2.125,cy+.09                                       # trunnion
prof('WS_Trunnion_L',tx-.115,tx-.085,[(cy-.05,1.95),(cy+.10,1.95),(TY+.04,TZ+.02),(TY,TZ+.045),(TY-.04,TZ+.02)],GREEN); prof('WS_Trunnion_R',tx+.085,tx+.115,[(cy-.05,1.95),(cy+.10,1.95),(TY+.04,TZ+.02),(TY,TZ+.045),(TY-.04,TZ+.02)],GREEN)
SX=tx+.375                                               # sight centre; arm runs below it and up its outer side
box('WS_Arm_Inner',(tx+.27,cy+.03,1.955),(.40,.10,.075),GREEN,.012); prof('WS_Arm_Outer',SX+.10,SX+.125,[(cy-.02,1.92),(cy+.08,1.92),(TY+.035,2.00),(TY+.035,TZ+.01),(TY,TZ+.035),(TY-.035,TZ+.01),(TY-.035,2.02)],GREEN)
cyl('WS_Arm_Pin',.022,.05,'x',(SX+.115,TY,TZ),DARK,16)
prof('WS_Sight',SX-.095,SX+.095,[(ty+.07,2.055),(ty+.36,2.055),(ty+.44,2.225),(ty+.07,2.225)],GREEN); prof('WS_Sight_Hood',SX-.10,SX+.10,[(ty+.05,2.222),(ty+.47,2.222),(ty+.47,2.232),(ty+.05,2.232)],GREEN,0)
_n=Vector((0,.17,-.08)).normalized(); _r=(-math.atan2(.08,.17),0,0); _p=Vector((SX-.01,ty+.402,2.138))
lathe('WS_Lens_Ring',[(.062,0),(.078,0),(.078,.014),(.062,.018)],'y',_p,BLACK,28,caps=False,rot=_r); cyl('WS_Lens',.062,.006,'y',_p+_n*.006,LENS,28,rot=_r)
box('WS_Sight_Rear',(SX,ty+.045,2.150),(.10,.06,.08),BLACK,.012)
tube('WS_Sight_Guard',fillet([(SX+.09,ty+.30,2.235),(SX+.09,ty+.47,2.235),(SX+.09,ty+.545,2.08),(SX-.10,ty+.545,2.075),(SX-.13,ty+.30,2.075)],.035),.011,GREEN); tube('WS_Sight_Guard_Low',[(SX+.09,ty+.36,2.10),(SX+.09,ty+.53,2.10)],.009,GREEN)
box('WS_Cross_Tube',(tx+.19,TY,TZ),(.20,.07,.07),GREEN,.015); prof('WS_Cradle',tx-.08,tx+.08,[(ty+.22,2.062),(ty+.46,2.062),(ty+.46,2.090),(ty+.22,2.090)],GREEN)
tube('WS_Cable',fillet([(tx+.13,cy-.10,TT),(tx+.14,cy-.14,1.90),(tx+.19,cy-.02,1.93),(tx+.24,cy+.0,1.95)],.05),.010,BLACK)
# 40 mm GMW; the ammunition box belongs to the station
GZ=2.165
y0=ty+.28; GUNSET=('GMW',); exec(compile(open(os.path.join(_h,'fennek_guns.py'),encoding='utf-8').read(),'fennek_guns.py','exec'))
_a=[(-.30,1.945),(-.265,1.905),(-.16,1.905),(-.10,1.965),(.10,1.965),(.16,1.905),(.265,1.905),(.30,1.945),(.30,2.06),(.265,2.09),(.11,2.09),(.05,2.03),(-.115,2.03),(-.125,2.135),(-.265,2.145),(-.30,2.11)]; k=len(_a)
mesh('WS_Ammo_Box',[(tx+x,y,z) for y in(ty+.485,ty+.655) for x,z in _a],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],GREEN,bevel=.012)
for i in(-1,1): box('WS_Ammo_Latch_%d'%(i+1),(tx+i*.303,ty+.57,2.00),(.014,.05,.10),GREEN,.003); tube('WS_Ammo_Grip_%d'%(i+1),fillet([(tx+i*.30,ty+.535,2.05),(tx+i*.33,ty+.535,2.05),(tx+i*.33,ty+.61,2.05),(tx+i*.30,ty+.61,2.05)],.01),.006,BLACK)
exec(compile(open(os.path.join(_h,'fennek_ws.py'),encoding='utf-8').read(),'fennek_ws.py','exec'))
# sensor mast: everything from the box upwards rises
mx,my=-.80,-.70; FL=1.768; yy=my-.05; H=.04
for nm,c,d in(('F',(mx,my+.190,1.745),(.40,.02,.03)),('B',(mx,my-.190,1.745),(.40,.02,.03)),('L',(mx-.190,my,1.745),(.02,.40,.03)),('R',(mx+.190,my,1.745),(.02,.40,.03))): box('Mast_Rim_'+nm,c,d,GREEN,.003)
box('Mast_Box',(mx,my,FL-.137),(.33,.33,.262),GREEN,.006); box('Mast_Box_Flange',(mx,my,FL),(.370,.370,.012),GREEN,.002); prof('Mast_Neck',mx-.10,mx+.10,[(my-.13,FL),(my+.13,FL),(my+.13,FL+.09),(my+.09,FL+.14),(my-.09,FL+.14),(my-.13,FL+.09)],GREEN,.01)
for i in(-1,1): box('Mast_Flap_%d'%(i+1),(mx+i*.145,my,FL+.075),(.012,.30,.14),GREEN,.002,rot=(0,i*math.radians(12),0))
cyl('Mast_Bearing',.095,.036,'z',(mx,my,FL+.158),DARK,28)
_y=[(yy-.115,1.945),(yy+.115,1.945),(yy+.115,2.275+H),(yy+.085,2.305+H),(yy-.085,2.305+H),(yy-.115,2.275+H)]   # broad, square-topped arm (refs/image.png)
prof('Sensor_Yoke',mx-.180,mx-.03,_y,GREEN,.012); box('Sensor_Yoke_Foot',(mx+.01,yy+.01,1.985),(.22,.22,.08),GREEN,.010)
hx,hy=mx+.115,my-.04
box('Sensor_Head',(hx,hy,2.21+H),(.265,.35,.31),GREEN,.010); prof('Sensor_Hood',hx-.14,hx+.14,[(hy+.19,2.365+H),(hy+.19,2.38+H),(hy-.17,2.375+H),(hy-.17,2.36+H)],GREEN,.003); box('Sensor_Face',(hx,hy+.178,2.21+H),(.245,.012,.29),GREEN,.004)
_o=[(sx_*.055+.045*math.cos(a),.045*math.sin(a)) for sx_,q0 in((1,-4),(-1,4)) for a in(math.pi*q/8 for q in range(q0,q0+9))]; k=len(_o)
mesh('Sensor_Window',[(hx+x,y,2.135+H+z) for y in(hy+.182,hy+.187) for x,z in _o],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],BLACK)
for nm,x,z,q in(('Thermal',-.005,2.285,.062),('Laser',-.062,2.135,.026),('Aux',-.004,2.135,.026),('Day',.056,2.135,.034)):
    lathe('Lens_Ring_'+nm,[(q,0),(q+.007,0),(q+.007,.010),(q,.012)],'y',(hx+x,hy+.182,z+H),BLACK,24,caps=False); cyl('Lens_'+nm,q,.006,'y',(hx+x,hy+.189,z+H),LENS,24)
tube('Sensor_Wiper',[(hx-.03,hy+.195,2.20+H),(hx+.07,hy+.195,2.195+H)],.007,BLACK,6)
cyl('Sensor_Pivot',.05,.03,'x',(mx-.19,yy,2.185+H),GREEN,24); tube('Sensor_Handle',fillet([(hx,hy-.07,2.365+H),(hx,hy-.05,2.41+H),(hx,hy+.05,2.41+H),(hx,hy+.07,2.365+H)],.02),.007,GREEN)

# stepped eight-sided lids that rest on the ring, and the upright barrel rest at the front roof edge (refs/image.png)
def lid(tag,x,y,r0,r1,z,M=None,k_=.97):
    O.remove(O['Hatch_Lid_'+tag]); a=r0*k_; b=r1-.012; q=a*.44
    out=[(-q,-b),(q,-b),(a,-b+(a-q)*.8),(a,a-(a-q)),(q,a),(-q,a),(-a,a-(a-q)),(-a,-b+(a-q)*.8)]; v=[];f=[]
    for sc_,h in((1,.058),(1,.070),(.80,.074),(.74,.092),(.45,.096)): v+=[(u*sc_,w*sc_+(1-sc_)*(a-b)*.5,h) for u,w in out]
    for l in range(4): f+=[(8*l+i,8*l+(i+1)%8,8*l+8+(i+1)%8,8*l+8+i) for i in range(8)]
    n=len(v); m=32; c=[((r1-.016)*math.cos(2*math.pi*i/m),(r1-.016)*math.sin(2*math.pi*i/m)) for i in range(m)]
    f+=[tuple(range(8)),tuple(range(32,40))]; v+=[(*p_,h) for h in(.010,.0585) for p_ in c]; f+=[tuple(range(n,n+m)),tuple(range(n+m,n+2*m))]+[(n+i,n+(i+1)%m,n+m+(i+1)%m,n+m+i) for i in range(m)]
    o=mesh('Hatch_Lid_'+tag,v,f,GREEN,bevel=.004); o.location=(x,y,z); bpy.context.view_layer.update()
    if M: o.matrix_world=M@o.matrix_world
lid('Driver',0,1.00,.30,.255,1.742,_R,DK); lid('Left',-.46,.08,.40,.31,1.735); lid('Gunner',tx,ty-.200,.225,.205,TT-.004)
_z=zr(1.46); box('Barrel_Rest_Base',(tx,1.46,_z+.010),(.13,.10,.022),GREEN,.004)
for i in(-1,1): box('Barrel_Rest_Lug_%d'%(i+1),(tx+i*.035,1.475,_z+.040),(.014,.05,.05),GREEN,.003)
cyl('Barrel_Rest_Pin',.010,.10,'x',(tx,1.48,_z+.045),DARK,10); prof('Barrel_Rest_Arm',tx-.026,tx+.026,[(1.462,_z+.030),(1.500,_z+.030),(1.490,_z+.120),(1.478,_z+.185),(1.425,_z+.185),(1.432,_z+.120)],GREEN,.006)

# ---- crew compartment ----
def apply(o,cutter,op):
    m=o.modifiers.new('x','BOOLEAN'); m.object=cutter; m.operation=op; m.solver='EXACT'
    while o.modifiers[0]!=m: 
        with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
def dele(o): me=o.data; O.remove(o); bpy.data.meshes.remove(me)
def convex(name,planes):
    """big box clipped by (point, outward normal) planes"""
    b=bmesh.new(); bmesh.ops.create_cube(b,size=8)
    for p,n in planes:
        r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=p,plane_no=n,clear_outer=True)
        bmesh.ops.contextual_create(b,geom=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)])
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(INNER)
    o=O.new(name,me); col.objects.link(o); return o
def off(a,b_,c,t=WALL):
    """plane through three hull points, moved inward by the wall thickness; returned for both sides"""
    a,b_,c=map(Vector,(a,b_,c)); n=(b_-a).cross(c-a).normalized()
    if n.dot(a-Vector((0,.4,1.0)))<0: n=-n
    r=[(a-n*t,n)]
    if abs(n.x)>1e-4: r.append((Vector(((a-n*t).x*-1,(a-n*t).y,(a-n*t).z)),Vector((-n.x,n.y,n.z))))
    return r
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
side_lo=off((sx(.4),0,.4),(sx(1.2),0,1.2),(sx(.4),1,.4))
up=convex('cavU',side_lo+off(D,BM,E1)+off(A,D,C)+off(mA,A,B)+off(B,(-B[0],B[1],B[2]),C)+off(C,(-C[0],C[1],C[2]),E1)+[((0,Y0,0),-Y),((0,0,1.175),-Z)])
lo_=convex('cavL',side_lo+[((0,Y0,0),-Y),((0,.74,0),Y),((0,0,FLOOR),-Z),((0,0,1.19),Z)])
ft=convex('cavF',[((.50,0,0),X),((-.50,0,0),-X),((0,.70,0),-Y),((0,1.78,0),Y),((0,0,.47),-Z),((0,0,1.19),Z)])
fd=convex('cavD',[((.625,0,0),X),((-.625,0,0),-X),((0,1.42,0),-Y),((0,1.775,0),Y),((0,0,.99),-Z),((0,0,1.20),Z)])      # recess for the ends of the dashboard
apply(up,lo_,'UNION'); apply(up,ft,'UNION'); apply(up,fd,'UNION'); dele(lo_); dele(ft); dele(fd); cav=up
b=bmesh.new(); b.from_mesh(hull.data); outer=BVHTree.FromBMesh(b); b.free()
b=bmesh.new(); b.from_mesh(cav.data); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=6,use_grid_fill=True)
d=sorted(((outer.find_nearest(v.co)[3],tuple(round(q,2) for q in v.co)) for v in b.verts)); print('WALL thinnest',round(d[0][0],3),'at',d[0][1]); 
b.free(); b=bmesh.new(); b.from_mesh(cav.data); print('CABIN volume m3',round(b.calc_volume(),2)); b.free()
hull.data.materials.append(INNER)
apply(hull,cav,'DIFFERENCE'); dele(cav)

# ---- openings ----
def prism(name,pts,n,h0,h1,m=INNER):
    k=len(pts); return mesh(name,[Vector(p)+n*h for h in(h0,h1) for p in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
def inset(P,t):
    """offset a convex outline inward"""
    k=len(P); cy=sum(p[0] for p in P)/k; cz=sum(p[1] for p in P)/k; L=[]
    for i in range(k):
        a,b_=P[i],P[(i+1)%k]; n=Vector((b_[1]-a[1],a[0]-b_[0])).normalized()
        if n.dot(Vector((cy-a[0],cz-a[1])))<0: n=-n
        L.append((n,n.dot(Vector(a))+t))
    out=[]
    for i in range(k):
        (n,c),(m,e)=L[i-1],L[i]; q=n.x*m.y-n.y*m.x; out.append(((c*m.y-e*n.y)/q,(n.x*e-m.x*c)/q))
    return out
DOOR=[(.657,.408),(.216,.408),(-.075,.695),(-.08,1.31),(-.055,1.365),(0,1.395),(.57,1.395),(.63,1.365),(.657,1.31)]
def indoor(y,z):
    k=len(DOOR); return len({(DOOR[(i+1)%k][0]-DOOR[i][0])*(z-DOOR[i][1])-(DOOR[(i+1)%k][1]-DOOR[i][1])*(y-DOOR[i][0])>0 for i in range(k)})==1
leaf={}
for s,t in((-1,'L'),(1,'R')):
    c=prism('cut',[(s*1.0,y,z) for y,z in inset(DOOR,.024)],X*s,0,.6,GREEN)
    l=O.new('Door_Leaf_'+t,hull.data.copy()); col.objects.link(l); l.parent=root; apply(l,c,'INTERSECT'); dele(c); leaf[t]=l
    c=prism('cut',[(s*1.0,y,z) for y,z in inset(DOOR,.016)],X*s,0,.6); apply(hull,c,'DIFFERENCE'); dele(c)
def cutwin(quad,uv,side=1,sh=.03):
    p=[Vector(q) for q in quad]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
    if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
    cu=sum(q[0] for q in uv)/4; cv=sum(q[1] for q in uv)/4; uv=[(u+(cu-u)*(.048+sh),v+(cv-v)*(.084+sh)) for u,v in uv]
    pt=lambda u,v:(p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v
    f=lambda q:Vector((q.x*side,q.y,q.z)); c=prism('cut',[f(pt(*q)) for q in uv],f(n),-.13,.05); apply(hull,c,'DIFFERENCE'); dele(c)
cutwin([mA,A,B,mB],[(.085,.20),(.915,.20),(.925,.87),(.075,.87)])
for s in(-1,1):
    cutwin([A,D,C,B],[(.12,.21),(.87,.21),(.90,.82),(.11,.82)],s); cutwin([D,BM,E1,C],[(.148,.44),(.775,.44),(.76,.70),(.15,.70)],s)
_q=[rp(0,.590,.03),rp(0,.940,.03)]; _q=[(p.y,p.z) for p in _q]+[(-1.960,1.04),(-2.014,.768),(-2.063,.645),(-2.078,.590)]; k=len(_q)      # compartment behind the left rear flap: cable reel (photo 35)
c=mesh('cut',[(x,y,z) for x in(-1.04,-.50) for y,z in _q],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],INNER); apply(hull,c,'DIFFERENCE'); dele(c)
c=box('cut',(0,0,0),(.352,.352,.60),INNER,0); c.data.transform(__import__('mathutils').Matrix.Translation((mx,my,1.785))); apply(hull,c,'DIFFERENCE'); dele(c)
lathe('Roof_Liner_WS',[(.347,.012),(.347,-.075)],'z',(tx,ty,1.735),INNER,40,caps=False)
for x,y,r in((0,1.00,.248),(-.46,.08,.303),(tx,ty,.352)):      # the ring's inner wall lines the opening
    c=cyl('cut',r,.4,'z',(0,0,0),INNER,40); c.data.transform(__import__('mathutils').Matrix.Translation((x,y,1.74))); apply(hull,c,'DIFFERENCE'); dele(c)
for o in[hull]+list(leaf.values()):                     # slivers from the cuts would break the edge bevel
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.dissolve_degenerate(b,dist=.0015,edges=b.edges); bmesh.ops.dissolve_limit(b,angle_limit=.002,verts=b.verts,edges=b.edges,delimit={'MATERIAL'}); b.to_mesh(o.data); b.free()
b=bmesh.new(); b.from_mesh(hull.data)
print('HULL open',sum(e.is_boundary for e in b.edges),'nonmanifold',sum(not e.is_manifold for e in b.edges),'faces',len(b.faces)); b.free()
for l in leaf.values():
    b=bmesh.new(); b.from_mesh(l.data); print(l.name,'open',sum(e.is_boundary for e in b.edges),'faces',len(b.faces),'vol',round(b.calc_volume(),4)); b.free()

# ---- pivots ----
def pivot(name,loc,parent=root,axis='Z',lim=None,slide=None,size=.12):
    """empty that moves on one axis only; lim in degrees, slide in metres"""
    e=O.new(name,None); e.empty_display_type='ARROWS'; e.empty_display_size=size; PIV.objects.link(e); e.parent=parent
    bpy.context.view_layer.update(); e.matrix_world=__import__('mathutils').Matrix.Translation(loc); bpy.context.view_layer.update()
    i='XYZ'.index(axis); e.lock_scale=(True,)*3; e.lock_location=[not(slide and q==i) for q in range(3)]; e.lock_rotation=[bool(slide) or q!=i for q in range(3)]
    e['axis']=axis
    if lim:
        e['min_deg'],e['max_deg']=lim; c=e.constraints.new('LIMIT_ROTATION'); c.owner_space='LOCAL'; a=axis.lower()
        setattr(c,'use_limit_'+a,True); setattr(c,'min_'+a,math.radians(lim[0])); setattr(c,'max_'+a,math.radians(lim[1])); c.use_transform_limit=True
    if slide: 
        e['travel_m']=slide; base=e.location[i]; c=e.constraints.new('LIMIT_LOCATION'); c.owner_space='LOCAL'; a=axis.lower()
        for k,v in(('min_',base),('max_',base+slide)): setattr(c,'use_'+k+a,True); setattr(c,k+a,v)
        c.use_transform_limit=True
    return e
def attach(p,*names):
    bpy.context.view_layer.update(); ex={n for n in names if not n.endswith('*')}; pre=tuple(n[:-1] for n in names if n.endswith('*'))
    for o in list(O):
        if o.type=='MESH' and (o.name in ex or o.name.startswith(pre)):
            w=o.matrix_world.copy(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=w
def point(name,loc,parent=root,rot=(0,0,0),kind='SINGLE_ARROW'):
    e=O.new(name,None); e.empty_display_type=kind; e.empty_display_size=.1; PTS.objects.link(e); e.parent=parent
    bpy.context.view_layer.update(); e.matrix_world=__import__('mathutils').Matrix.LocRotScale(Vector(loc),__import__('mathutils').Euler(rot),None); return e
for s,t in((-1,'L'),(1,'R')):
    p=pivot('Pivot_Door_'+t,(s*1.305,.69,.90),lim=(0,85) if s>0 else (-85,0))
    attach(p,'Door_Leaf_'+t,'Door_'+t,'Door_Upper_'+t,'Door_Handle_Panel_'+t,'Door_Handle_'+t,'Door_Handle_Hub_'+t,'Door_HingeArm_Low_'+t,'Door_HingeArm_Top_'+t)
    k=0
    for o in list(O):
        if o.name.startswith('Bolt_Hull_'+t) and indoor(o.location.y,o.location.z): attach(p,o.name); k+=1
    print('door bolts',t,k)
    m=pivot('Pivot_Mirror_'+t,(s*.97,1.93,1.365),lim=(0,75) if s>0 else (-75,0)); attach(m,'Mirror_Frame_'+t,'Mirror_Bar_'+t,'Mirror_Main_'+t,'Mirror_Low_'+t,'Mirror_Glass_Main_'+t,'Mirror_Glass_Low_'+t)
    for i in range(3):
        o=O['Smoke_%s_%d'%(t,i+1)]; bpy.context.view_layer.update(); q=o.matrix_world
        e=point('Muzzle_Smoke_%s_%d'%(t,i+1),q@Vector((0,0,.16))); e.matrix_world=__import__('mathutils').Matrix.Translation(q@Vector((0,0,.16)))@q.to_3x3().to_4x4()
for tag,x,y,r1,z in(('Driver',0,1.00,.255,1.742),('Left',-.46,.08,.31,1.735),('Gunner',tx,ty-.200,.205,TT-.004)):
    p=pivot('Pivot_Hatch_'+tag,(_R@Vector((x,y-r1-.035,z+.085)) if tag=='Driver' else (x,y-r1-.035,z+.085)),axis='X',lim=(0,100))
    if tag=='Driver': p.rotation_euler.z=DH; bpy.context.view_layer.update()
    attach(p,'Hatch_Lid_'+tag,'Hatch_Hinge_'+tag,'Hatch_Grip_'+tag)
TRAVEL=.88                                              # 2.42 m lowered to 3.30 m raised
lift=pivot('Pivot_Mast_Lift',(mx,my,FL),axis='Z',slide=TRAVEL)
yaw=pivot('Pivot_Sensor_Yaw',(mx,my,1.945),lift); tilt=pivot('Pivot_Sensor_Tilt',(mx,yy,2.185+H),yaw,'X',(-20,20))
attach(yaw,'Sensor_Yoke','Sensor_Yoke_Foot'); attach(tilt,'Sensor_Head','Sensor_Hood','Sensor_Face','Sensor_Window','Sensor_Wiper','Lens_*','Sensor_Pivot','Sensor_Handle')
cyl('Mast_Tube_Inner',.070,1.07,'z',(mx,my,1.505-.535),BLACK,24); attach(lift,'Mast_Tube_Inner','Mast_Box','Mast_Box_Flange','Mast_Neck','Mast_Flap_*','Mast_Bearing')
lathe('Mast_Tube_Outer',[(.074,.42),(.086,.42),(.086,1.455),(.074,1.455)],'z',(mx,my,0),INNER,24); box('Mast_Tube_Foot',(mx,my,.415),(.20,.20,.03),DARK,.004)
wyaw=pivot('Pivot_WS_Yaw',(tx,ty,TT)); wel=pivot('Pivot_WS_Elevation',(tx,TY,TZ),wyaw,'X',(-10,ELMAX)); mount=pivot('Mount_Weapon',(tx,ty+.28,2.085),wel); mount.lock_rotation=(True,)*3
attach(wel,'WS_Sight*','WS_Lens*','WS_Cross_Tube','WS_Cradle*','WS_Ammo_*'); attach(mount,'GMW_*')
attach(wyaw,'WS_Turntable','WS_Rod_*','WS_Foot','WS_Column*','Bolt_WS_*','WS_Bellows','WS_Peri_*','WS_Trunnion_*','WS_Arm_*','WS_Cable*','WS_Socket_*','Hatch_Ring_Gunner','Hatch_Spring_Gunner')
_g=O['Pivot_Hatch_Gunner']; _w=_g.matrix_world.copy(); _g.parent=wyaw; _g.location=wyaw.matrix_world.inverted()@_w.translation
L90=(math.radians(-90),0,0)                             # arrow (+Z) pointing forward
point('Muzzle_Weapon',(tx,y0+.709,GZ),mount,L90); point('Camera_WS',(SX-.01,ty+.43,2.13),wel,L90); point('Camera_Sensor',(hx,hy+.21,2.21+H),tilt,L90)

# ---- interior, reversing camera, markings ----
n0=set(O)
exec(compile(open(os.path.join(_h,'fennek_interior.py'),encoding='utf-8').read(),'fennek_interior.py','exec'))
exec(compile(open(os.path.join(_h,'fennek_interior_detail.py'),encoding='utf-8').read(),'fennek_interior_detail.py','exec'))
exec(compile(open(os.path.join(_h,'fennek_consoles.py'),encoding='utf-8').read(),'fennek_consoles.py','exec'))
for o in set(O)-n0:
    if o.type=='MESH' and not o.name.startswith(('Mark_','Rear_Camera')): col.objects.unlink(o); INT.objects.link(o)
for n,x,y,z in(('Driver',0,.88,.745),('Left',-.46,.01,.745),('Right',.46,.01,.745)): point('Seat_'+n,(x,y,z),kind='CONE')
point('LookOut_Left',(-.46,.08,.70),kind='CONE'); point('LookOut_Driver',(0,1.00,.70),kind='CONE'); point('LookOut_Gunner',(tx,ty-.195,.70),wyaw,kind='CONE')
point('GetIn_L',(-1.75,.25,0),kind='CONE'); point('GetIn_R',(1.75,.25,0),kind='CONE')

# ---- cable reel, tripod, changeable signs ----
n0=set(O)
exec(compile(open(os.path.join(_h,'fennek_reel.py'),encoding='utf-8').read(),'fennek_reel.py','exec'))

# ---- alternative weapons and camouflage cover ----
exec(compile(open(os.path.join(_h,'fennek_extras.py'),encoding='utf-8').read(),'fennek_extras.py','exec'))

# ---- Fennek 1A2 ----
exec(compile(open(os.path.join(_h,'fennek_a2.py'),encoding='utf-8').read(),'fennek_a2.py','exec'))

# ---- JFST, Pionier, MG5 ----
exec(compile(open(os.path.join(_h,'fennek_roles.py'),encoding='utf-8').read(),'fennek_roles.py','exec'))

# ---- close-up parts, only in the nearest detail level ----
exec(compile(open(os.path.join(_h,'fennek_closeup.py'),encoding='utf-8').read(),'fennek_closeup.py','exec'),dict(globals()))

# ---- timeline demo: frame 1 closed, 50 everything open, 100 closed ----
sc.frame_start,sc.frame_end=1,100
def demo(e,idx,val,path='rotation_euler'):
    v=getattr(e,path); a=v[idx]
    for f,q in((1,a),(50,a+val),(100,a)): v[idx]=q; e.keyframe_insert(path,index=idx,frame=f)
R=math.radians
demo(O['Pivot_Door_L'],2,R(-80)); demo(O['Pivot_Door_R'],2,R(80)); demo(O['Pivot_Hatch_Driver'],0,R(95)); demo(O['Pivot_Hatch_Left'],0,R(95)); demo(O['Pivot_Hatch_Gunner'],0,R(95)); demo(lift,2,TRAVEL,'location'); demo(yaw,2,R(40)); demo(wyaw,2,R(-35)); demo(wel,0,R(20))
sc.frame_set(1); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); tri=0; top=0; ti=0
for o in O:
    if o.type!='MESH' or not o.users_collection: continue
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); tri+=len(me.loop_triangles); ti+=len(me.loop_triangles) if INT in o.users_collection else 0
for c in(WPN,COV,A2C,ROLE):
    for o in c.objects: o.hide_set(True)
print('TRIS',tri,'interior',ti,'objects',len(O),'pivots',len(PIV.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(_h,'fennek_functional.blend'))
import sys; sys.path.insert(0,_h); import no_user_name; no_user_name.clean(os.path.join(_h,'fennek_functional.blend'))
