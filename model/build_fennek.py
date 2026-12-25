"""Fennek exterior blockout. Metres, +Y forward, +X vehicle right, ground at Z=0, origin midway between axles.
Measured from refs/01 (side), 26 (front), 12 (rear), 07 (roof). Run: blender -b --factory-startup -P build_fennek.py"""
import bpy, math, os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_homefile(use_empty=True)
sc=bpy.context.scene; sc.unit_settings.system='METRIC'
col=bpy.data.collections.new('Fennek'); sc.collection.children.link(col)
AXLE=1.44; WR=.51; WW=.335; TRACK=1.06

def mat(n,c,r=.8,m=0):
    x=bpy.data.materials.new(n); x.diffuse_color=(*c,1); x.use_nodes=True
    b=next(k for k in x.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return x
GREEN=mat('Paint_Green',(.075,.105,.05)); BLACK=mat('Rubber_Black',(.012,.012,.013)); GLASS=mat('Glass',(.02,.035,.04),.12)
DARK=mat('Dark_Steel',(.03,.032,.03),.6); ORANGE=mat('Light_Orange',(.7,.15,.01),.3); LAMP=mat('Lamp',(.75,.75,.7),.15); RED=mat('Light_Red',(.5,.01,.01),.3); WHITE=mat('Plate_White',(.7,.7,.7))
root=bpy.data.objects.new('Fennek_ROOT',None); col.objects.link(root)

def mesh(name,v,f,m,parent=root,bevel=0):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.validate(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.parent=parent
    import bmesh
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    if bevel:
        q=o.modifiers.new('Bevel','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def box(name,c,s,m=GREEN,bevel=.008,rot=(0,0,0),parent=root):
    v=[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,parent,bevel); o.location=c; o.rotation_euler=rot; return o
def lathe(name,prof,axis,c,m,n=48,parent=root,rot=None):
    """prof: (radius, offset along axis)"""
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,h in prof:
            p=(r*math.cos(a),r*math.sin(a),h)
            v.append({'z':p,'x':(p[2],p[0],p[1]),'y':(p[0],p[2],p[1])}[axis])
    for i in range(n):
        j=(i+1)%n
        for q in range(k-1): f.append((i*k+q,j*k+q,j*k+q+1,i*k+q+1))
    if prof[0][0]>1e-4: f.append(tuple(i*k for i in range(n)))
    if prof[-1][0]>1e-4: f.append(tuple(i*k+k-1 for i in range(n)))
    o=mesh(name,v,f,m,parent); o.location=c
    if rot: o.rotation_euler=rot
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    try: o.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    return o
def cyl(name,r,h,axis,c,m,n=32,**k): return lathe(name,[(r,-h/2),(r,h/2)],axis,c,m,n,**k)

# ---- hull ----
BELT=1.225; SILL=.34
def sx(z): return 1.21+(1.275-1.21)*(z-SILL)/(BELT-SILL)      # lower side leans out towards the belt
FA=[(1.97,.83),(1.64,1.12),(1.17,1.12),(.86,.83),(.80,SILL)]                       # front arch (y,z)
RA=[(-.86,SILL),(-.90,.74),(-1.05,1.03),(-1.28,1.18),(-1.62,1.18),(-1.86,1.01),(-2.02,.74),(-2.13,.50)]  # rear arch
A=(.80,1.85,1.31); B=(.69,1.555,1.76); C=(1.045,.69,1.735); D=(1.275,1.03,BELT)
FR=(1.275,2.05,BELT); FB=(1.05,2.05,.50); FM=(sx(.83),1.97,.83); N0=(.90,2.48,1.10); N1=(.68,2.73,.95); N2=(.66,2.66,.62)
E1=(1.045,-.83,1.735); BM=(1.275,-.83,BELT); RT=(1.20,-2.60,1.55); RB=(1.275,-2.62,BELT); RL=(sx(.5),-2.28,.50)
G1=(.66,1.95,.40); IN=.68
V=[];F=[]
def face(ps):
    for s in(1,-1):
        i=len(V); V.extend((p[0]*s,p[1],p[2]) for p in ps); F.append(tuple(range(i,i+len(ps))))
def mid(ps):   # half-width strip mirrored into one face
    i=len(V); V.extend(ps); V.extend((-p[0],p[1],p[2]) for p in reversed(ps)); F.append(tuple(range(i,i+2*len(ps))))
face([FR]+[(sx(z),y,z) for y,z in FA+RA]+[RL,RB,BM,D])     # lower side with both arches
for arch in(FA,RA):
    for (y,z),(y2,z2) in zip(arch,arch[1:]): face([(sx(z),y,z),(sx(z2),y2,z2),(IN,y2,z2),(IN,y,z)])
    face([(IN,y,z) for y,z in arch])                           # inner well wall
face([D,BM,E1,C]); face([BM,RB,RT]); face([BM,RT,E1])          # upper side
face([A,D,C,B]); face([FR,D,A]); face([N1,N0,A]); face([N0,FR,A]); face([N0,FR,FM]); face([N0,FM,FB]); face([N0,FB,N2]); face([N0,N2,N1])
face([FM,FB,(IN,2.03,.5),(IN,1.97,.83)])
mid([N1,A]); mid([A,B]); mid([N1,N2]); mid([N2,G1])
face([N2,FB,G1]); face([FB,(IN,2.03,.5),G1])
mid([B,C]); mid([C,E1]); mid([E1,RT]); mid([RT,RB]); mid([RB,RL])
face([(sx(.5),-2.13,.5),RL,(IN,-2.28,.5),(IN,-2.13,.5)])
mid([(IN,2.03,.5),(IN,.80,SILL)]); mid([G1,(IN,2.03,.5)]); mid([(1.21,.80,SILL),(1.21,-.86,SILL)]); mid([(IN,-.86,SILL),(IN,-2.13,.5)]); mid([(IN,-2.13,.5),(IN,-2.28,.5)])
hull=mesh('Hull',V,F,GREEN)

# ---- plates that lie on a hull face ----
def onplane(name,quad,uv,m,t=.012,lift=.0,side=1):
    """polygon in bilinear (u,v) of quad p00,p10,p11,p01, extruded along the normal"""
    p=[Vector(q) for q in quad]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
    if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
    pt=lambda u,v:(p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v
    a=[pt(*q)+n*(lift-.004) for q in uv]; b=[pt(*q)+n*(lift+t) for q in uv]; k=len(uv)
    v=[Vector((q.x*side,q.y,q.z)) for q in a+b]
    return mesh(name,v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
def ylerp(pts): # y,z on lower side
    return pts
mA=(-A[0],A[1],A[2]); mB=(-B[0],B[1],B[2])
onplane('Windscreen_Frame',[mA,A,B,mB],[(.02,.05),(.98,.05),(.98,.96),(.02,.96)],GREEN,.02)
onplane('Windscreen',[mA,A,B,mB],[(.08,.12),(.92,.12),(.93,.90),(.07,.90)],GLASS,.006,.02)
def sideplate(name,pts,m,s,t=.015):
    k=len(pts); a=[(s*(sx(z)-.004),y,z) for y,z in pts]; b=[(s*(sx(z)+t),y,z) for y,z in pts]
    return mesh(name,a+b,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
for s,t in((-1,'L'),(1,'R')):
    q=[A,D,C,B]
    onplane('SideWindow_Frame_'+t,q,[(.05,.06),(.95,.06),(.96,.95),(.05,.95)],GREEN,.02,side=s)
    onplane('SideWindow_'+t,q,[(.13,.16),(.88,.16),(.91,.84),(.12,.84)],GLASS,.006,.02,side=s)
    up=[D,BM,E1,C]
    onplane('Slit_Frame_'+t,up,[(.09,.30),(.93,.30),(.92,.88),(.13,.88)],GREEN,.018,side=s)
    onplane('Slit_Window_'+t,up,[(.13,.42),(.88,.42),(.87,.74),(.17,.74)],GLASS,.005,.018,side=s)
    sideplate('Door_'+t,[(.66,.37),(.24,.37),(-.02,.66),(-.02,1.21),(.60,1.21),(.66,1.14)],GREEN,s)
    box('Door_Handle_'+t,(s*1.285,.10,.86),(.03,.24,.035),DARK,rot=(math.radians(8),0,0))
    for z in(.50,1.14): box('Door_Hinge_%s_%d'%(t,z*100),(s*(sx(z)+.02),.70,z),(.03,.12,.05),DARK)
    # arch trims
    for nm,arch,w in(('Front',FA,.06),('Rear',RA,.07)):
        cy=AXLE if nm=='Front' else -AXLE; v=[];f=[]
        for y,z in arch:
            d=Vector((y-cy,z-.5)); d=d.normalized()*w
            v+=[(s*(sx(z)-.01),y,z),(s*(sx(z)+.055),y,z),(s*(sx(z)+.055),y+d.x*.5,z+d.y*.5),(s*(sx(z)-.01),y+d.x,z+d.y)]
        for i in range(len(arch)-1): f+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
        f+=[(0,1,2,3),tuple(4*len(arch)-4+j for j in range(4))]
        mesh('Arch_%s_%s'%(nm,t),v,f,BLACK)
    box('Mudflap_'+t,(s*1.07,-2.15,.42),(.34,.02,.30),BLACK,rot=(math.radians(-12),0,0))
    # lights
    box('Headlight_Pocket_'+t,(s*.82,2.48,.93),(.19,.22,.19),DARK); cyl('Headlight_'+t,.07,.03,'y',(s*.82,2.60,.93),LAMP)
    box('Indicator_'+t,(s*.98,2.17,.58),(.13,.10,.09),ORANGE)
    lathe('Tow_Eye_'+t,[(.035,-.02),(.06,-.02),(.06,.02),(.035,.02)],'x',(s*.50,2.66,.56),DARK,20)
    lathe('Lift_Ring_'+t,[(.03,-.015),(.055,-.015),(.055,.015),(.03,.015)],'y',(s*.72,2.0,1.34),GREEN,20)
    # mirrors
    box('Mirror_Main_'+t,(s*1.34,1.90,1.60),(.16,.07,.26),BLACK,.02); box('Mirror_Low_'+t,(s*1.32,1.90,1.38),(.20,.08,.14),BLACK,.02)
    box('Mirror_Post_'+t,(s*1.0,1.90,1.50),(.03,.03,.44),BLACK,.004)
    for z in(1.44,1.71): box('Mirror_Arm_%s_%d'%(t,z*100),(s*1.13,1.90,z),(.28,.025,.025),BLACK,.004)
    # rear corner: smoke launchers, lights
    box('Launcher_Base_'+t,(s*1.0,-2.64,1.36),(.46,.10,.20),GREEN)
    for i in range(3): cyl('Smoke_%s_%d'%(t,i+1),.04,.22,'z',(s*(.86+.14*i),-2.68,1.51),DARK,20,rot=(math.radians(35),0,0))
    box('Rear_Lights_'+t,(s*1.0,-2.70,1.30),(.26,.03,.09),ORANGE); cyl('Rear_Reflector_'+t,.04,.03,'y',(s*1.08,-2.42,.72),RED,20)
    # wheels
    for nm,y in(('F',AXLE),('R',-AXLE)):
        h=WW/2
        tyre=lathe('Tyre_%s%s'%(nm,t),[(.29,-h+.03),(.33,-h+.005),(.44,-h),(.49,-h+.03),(WR,-h+.07),(WR,h-.07),(.49,h-.03),(.44,h),(.33,h-.005),(.29,h-.03),(.29,-h+.03)],'x',(s*TRACK,y,WR),BLACK,64)
        rim=lathe('Rim_%s%s'%(nm,t),[(0,-h+.04),(.29,-h+.04),(.29,h-.02),(.262,h-.015),(.25,h-.05),(.17,h-.045),(.12,h-.02),(.09,h-.01),(0,h-.01)],'x',(0,0,0),GREEN,48,parent=tyre)
        if s<0: rim.rotation_euler=(0,0,math.pi)
        for i in range(10):
            a=math.pi*2*i/10; cyl('Bolt_%s%s_%d'%(nm,t,i),.018,.03,'x',(s*(h-.03),.205*math.cos(a),.205*math.sin(a)),DARK,12,parent=tyre)
    cyl('Axle_Stub_F'+t,.07,.45,'x',(s*.80,AXLE,WR),DARK,16); cyl('Axle_Stub_R'+t,.07,.45,'x',(s*.80,-AXLE,WR),DARK,16)

# ---- front, rear, roof ----
box('Plate_Front',(0,2.715,.84),(.52,.012,.11),WHITE,0,rot=(math.radians(-12),0,0)); box('Winch',(.0,2.66,.66),(.34,.10,.14),GREEN); cyl('Winch_Roller',.05,.06,'y',(.17,2.72,.68),DARK,20)
box('Rear_Hatch',(0,-2.465,.88),(.95,.03,.58),GREEN,.02,rot=(math.radians(25),0,0)); box('Plate_Rear',(-.76,-2.445,.80),(.50,.015,.11),WHITE,0,rot=(math.radians(25),0,0)); box('Tow_Hitch',(0,-2.42,.55),(.20,.22,.12),DARK)
lathe('Hatch_Front',[(0,0),(.31,0),(.31,.04),(.27,.065),(0,.065)],'z',(-.36,.92,1.74),GREEN,40)
lathe('Hatch_Rear',[(0,0),(.34,0),(.34,.05),(.30,.075),(0,.075)],'z',(-.40,.06,1.735),GREEN,40)
def zd(y): return 1.735+(1.55-1.735)*(y+.83)/(-2.60+.83)
sl=math.atan2(1.735-1.55,1.77)
for i,x in enumerate((-.62,-.31,0,.31,.62)): box('Deck_Rib_%d'%i,(x,-1.75,zd(-1.75)+.012),(.05,1.5,.03),GREEN,.004,rot=(sl,0,0))
box('Deck_Hinge',(0,-.86,1.745),(1.7,.05,.03),DARK); box('Rear_Stowage',(.62,-1.22,zd(-1.22)+.10),(.72,.60,.20),GREEN,.03,rot=(sl,0,0))
# sensor mast, lowered (left side, behind the slit window)
mx,my=-.80,-.72
box('Mast_Base',(mx,my,1.80),(.30,.30,.16)); cyl('Mast_Neck',.07,.12,'z',(mx,my,1.92),DARK); box('Sensor_Yoke',(mx-.10,my-.04,2.13),(.13,.20,.40),GREEN,.03); box('Sensor_Head',(mx+.10,my+.02,2.24),(.26,.36,.33),GREEN,.02)
cyl('Sensor_Lens_Main',.075,.03,'y',(mx+.10,my+.21,2.31),GLASS,28); box('Sensor_Lens_Low',(mx+.10,my+.205,2.15),(.20,.02,.08),GLASS)
# weapon station (right side)
wx,wy=.48,.42
lathe('WS_Ring',[(0,0),(.30,0),(.30,.05),(.24,.07),(0,.07)],'z',(wx,wy,1.74),GREEN,40); box('WS_Pedestal',(wx,wy-.05,1.95),(.22,.22,.36)); box('WS_Cradle',(wx,wy+.05,2.15),(.30,.44,.12)); box('WS_Optic',(wx+.24,wy+.10,2.12),(.17,.28,.20),GREEN,.015); cyl('WS_Optic_Lens',.06,.02,'y',(wx+.24,wy+.245,2.12),GLASS,24)
box('WS_AmmoBox',(wx-.24,wy,2.05),(.16,.34,.24)); box('WS_Gun',(wx,wy+.20,2.11),(.10,.55,.12),DARK); cyl('WS_Barrel',.022,.45,'y',(wx,wy+.68,2.12),DARK,16)

for o in col.objects:
    if o.type=='MESH': o['blockout']=True
sc['fennek_dims']='L5.58 W2.55 H2.29 published; wheelbase 2.88 estimated from photo 01'
# ---- report ----
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); lo=[9]*3;hi=[-9]*3;tri=0
for o in col.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); tri+=len(me.loop_triangles)
    for v in me.vertices:
        w=e.matrix_world@v.co
        for i in range(3): lo[i]=min(lo[i],w[i]);hi[i]=max(hi[i],w[i])
import bmesh
b=bmesh.new(); b.from_mesh(hull.data); print('HULL open edges',sum(e.is_boundary for e in b.edges),'nonmanifold',sum(not e.is_manifold for e in b.edges),'faces',len(b.faces)); b.free()
print('DIMS',[round(b-a,3) for a,b in zip(lo,hi)],'lowest',round(lo[2],3),'tris',tri,'objects',len(col.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'fennek_blockout.blend'))
