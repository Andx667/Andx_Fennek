"""Fennek exterior, exterior detail all round. Metres, +Y forward, +X vehicle right, ground at Z=0, origin midway between axles.
Measured from refs/01 (side), 26 (front), 12 (rear), 07 (roof). Run: blender -b --factory-startup -P build_fennek_detail.py"""
import bpy, math, os
from mathutils import Vector, Matrix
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
DARK=mat('Dark_Steel',(.03,.032,.03),.6); STEEL=mat('Steel',(.22,.22,.215),.42,1); ORANGE=mat('Light_Orange',(.7,.15,.01),.3); LAMP=mat('Lamp',(.42,.44,.43),.08); RED=mat('Light_Red',(.5,.01,.01),.3); WHITE=mat('Plate_White',(.7,.7,.7))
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
def lathe(name,prof,axis,c,m,n=48,parent=root,rot=None,caps=True):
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
    if caps and prof[0][0]>1e-4: f.append(tuple(i*k for i in range(n)))
    if caps and prof[-1][0]>1e-4: f.append(tuple(i*k+k-1 for i in range(n)))
    o=mesh(name,v,f,m,parent); o.location=c
    if rot: o.rotation_euler=rot
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    try: o.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    return o
def cyl(name,r,h,axis,c,m,n=32,**k): return lathe(name,[(r,-h/2),(r,h/2)],axis,c,m,n,**k)

def tube(name,pts,rad,m,n=8,parent=root,closed=False):
    """swept round bar through pts"""
    P=[Vector(p) for p in pts]; k=len(P); v=[]; f=[]; up=None
    for i,p in enumerate(P):
        a=P[(i-1)%k] if (closed or i) else p; b=P[(i+1)%k] if (closed or i<k-1) else p
        d=(b-a).normalized()
        if up is None: up=d.orthogonal().normalized()
        up=(up-d*up.dot(d)).normalized(); w=d.cross(up)
        v+=[p+(up*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*rad for j in range(n)]
    for i in range(k if closed else k-1):
        q=(i+1)%k
        f+=[(i*n+j,i*n+(j+1)%n,q*n+(j+1)%n,q*n+j) for j in range(n)]
    if not closed: f+=[tuple(range(n)),tuple(range((k-1)*n,k*n))]
    o=mesh(name,v,f,m,parent)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def fillet(pts,rad,n=4):
    P=[Vector(p) for p in pts]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u=(a-b).normalized()*rad; w=(c-b).normalized()*rad
        for i in range(n+1):
            t=i/n; out.append((b+u)*(1-t)**2+b*2*t*(1-t)+(b+w)*t*t)
    return out+[P[-1]]
_bolt=None
def bolt(name,p,n,rad=.011,m=GREEN):
    """dome bolts share one mesh"""
    global _bolt
    if _bolt is None:
        _bolt=lathe('BoltDome',[(1,0),(.8,.45),(0,.6)],'z',(0,0,0),m,8); me=_bolt.data; bpy.data.objects.remove(_bolt); _bolt=me
    o=bpy.data.objects.new(name,_bolt); col.objects.link(o); o.parent=root; o.location=p; o.scale=(rad,)*3
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(n)); return o
# ---- hull ----
BELT=1.225; SILL=.34
def sx(z): return 1.21+(1.275-1.21)*(z-SILL)/(BELT-SILL)      # lower side leans out towards the belt
FA=[(1.64,1.12),(1.17,1.12),(.86,.83),(.80,SILL)]                       # front arch (y,z)
RA=[(-.86,SILL),(-.90,.80),(-.985,.97),(-1.12,1.09),(-1.275,1.165),(-1.46,1.185),(-1.64,1.155),(-1.775,1.07),(-1.90,.94),(-1.99,.76),(-2.04,.64),(-2.10,.50)]  # rear arch
A=(.80,1.85,1.31); B=(.69,1.555,1.76); C=(1.045,.69,1.735); D=(1.275,1.03,BELT)
BF=(1.275,1.70,BELT); H1=(1.215,1.98,1.265)                     # belt front, hood hinge corner
K1=(.91,2.48,1.144); K2=(.695,2.48,1.144); K3=(.695,2.66,1.10)  # headlight notch, hood crease
S1=(.695,2.73,1.03); B1=(.695,2.70,.76)                         # hood seam, nose plate bottom
L1=(.695,2.66,.82); L2=(.695,2.48,.86); L3=(.87,2.48,.855); L4=(.82,2.55,.82)  # ledge under the headlight
C2=(.83,2.44,.70); CH=(1.08,2.0,.78)                            # chin corner, chamfer rear bottom
E1=(1.045,-.83,1.735); BM=(1.275,-.83,BELT); RT=(1.275-.451*(1.55-BELT),-2.59,1.55); RB=(1.275,-2.57,BELT); RL=(sx(.5),-2.21,.50)

_n=(Vector(H1)-Vector(K1)).cross(Vector(CH)-Vector(K1))          # keep the big chamfer panel flat
_d=_n.dot(Vector(K1)); C2=(C2[0],(_d-_n.x*C2[0]-_n.z*C2[2])/_n.y,C2[2]); L3=((_d-_n.y*L3[1]-_n.z*L3[2])/_n.x,L3[1],L3[2])
print('CHAMFER C2',[round(q,3) for q in C2],'L3',[round(q,3) for q in L3])
GT=(.64,2.52,.68); GB=(.47,1.95,.40); IN=.68; I0=(IN,2.0,.78); I1=(.50,2.0,.42)
V=[];F=[]
def face(ps):
    for s in(1,-1):
        i=len(V); V.extend((p[0]*s,p[1],p[2]) for p in ps); F.append(tuple(range(i,i+len(ps))))
def mid(ps):   # half-width strip mirrored into one face
    i=len(V); V.extend(ps); V.extend((-p[0],p[1],p[2]) for p in reversed(ps)); F.append(tuple(range(i,i+2*len(ps))))
face([BF]+[(sx(z),y,z) for y,z in FA+RA]+[RL,RB,BM,D])     # lower side with both arches
for arch in(FA,RA):
    for (y,z),(y2,z2) in zip(arch,arch[1:]): face([(sx(z),y,z),(sx(z2),y2,z2),(IN,y2,z2),(IN,y,z)])
face([I0]+[(IN,y,z) for y,z in FA]+[I1]); face([(IN,y,z) for y,z in RA])   # inner well walls
T=(sx(1.12),1.64,1.12)
face([CH,T,(IN,1.64,1.12),I0]); face([BF,H1,T]); face([H1,CH,T])
face([D,BM,E1,C]); face([BM,RB,RT]); face([BM,RT,E1])          # upper side
face([A,D,C,B]); face([H1,A,D]); face([H1,D,BF]); mid([H1,A]); mid([A,B])
mid([H1,K1,K2,K3]); mid([K3,S1]); mid([S1,B1])                 # hood, lip, nose plate
face([K2,K3,S1,B1,L1,L2]); face([K1,K2,L2,L3]); face([L1,L2,L3,L4])   # notch inner wall, back wall, ledge
face([L1,L4,C2,B1]); face([K1,H1,CH,C2,L3]); face([L3,C2,L4])   # chin, chamfer panel
mid([B1,GT]); face([B1,C2,GT]); face([GT,C2,CH]); face([GT,CH,I0]); face([GT,I0,I1]); face([GT,I1,GB]); mid([GT,GB]); mid([GB,I1])
mid([B,C]); mid([C,E1]); mid([E1,RT]); mid([RT,RB]); mid([RB,RL,(IN,-2.21,.5)])
face([(sx(.5),-2.10,.5),RL,(IN,-2.21,.5),(IN,-2.10,.5)])
mid([I1,(IN,.80,SILL)]); mid([(IN,.80,SILL),(1.21,.80,SILL),(1.21,-.86,SILL),(IN,-.86,SILL)]); mid([(IN,-.86,SILL),(IN,-2.10,.5)]); mid([(IN,-2.10,.5),(IN,-2.21,.5)])
hull=mesh('Hull',V,F,GREEN,bevel=.005)

# ---- plates that lie on a hull face ----
def onplane(name,quad,uv,m,t=.012,lift=.0,side=1):
    """polygon in bilinear (u,v) of quad p00,p10,p11,p01, extruded along the normal"""
    p=[Vector(q) for q in quad]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
    if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
    pt=lambda u,v:(p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v
    a=[pt(*q)+n*(lift-.004) for q in uv]; b=[pt(*q)+n*(lift+t) for q in uv]; k=len(uv)
    v=[Vector((q.x*side,q.y,q.z)) for q in a+b]
    return mesh(name,v,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
def ring(name,quad,o,i,m,t,lift=0,side=1):
    """frame with an opening: outer/inner polygons in (u,v), same point count"""
    p=[Vector(q) for q in quad]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
    if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
    pt=lambda u,v:(p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v
    k=len(o); v=[pt(*q)+n*h for h in(lift-.004,lift+t) for g in(o,i) for q in g]; f=[]
    for a in range(k):
        b=(a+1)%k; f+=[(a,b,k+b,k+a),(2*k+a,2*k+b,3*k+b,3*k+a),(a,b,2*k+b,2*k+a),(k+a,k+b,3*k+b,3*k+a)]
    ob=mesh(name,[Vector((q.x*side,q.y,q.z)) for q in v],f,m,bevel=.003); return ob,pt,n
WINDOWS={}; WIPERS={}      # for the window covers in fennek_extras.py
def window(tag,quad,o,i,side=1,nb=(7,3),gasket=.012):
    """bolted armour frame, rubber gasket and recessed pane"""
    WINDOWS[tag]=(quad,o,side)
    ob,pt,n=ring('Frame_'+tag,quad,o,i,GREEN,.022,side=side)
    cu=sum(q[0] for q in i)/4; cv=sum(q[1] for q in i)/4; g=[(q[0]+(cu-q[0])*gasket*4,q[1]+(cv-q[1])*gasket*7) for q in i]
    ring('Gasket_'+tag,quad,i,g,BLACK,.014,side=side); onplane('Glass_'+tag,quad,g,GLASS,.003,.004,side=side)
    c=0
    for a in range(4):
        b=(a+1)%4; cnt=nb[a%2]
        for q in range(cnt):
            w=(q+.5)/cnt; e=lambda P,x:P[a][x]*(1-w)+P[b][x]*w
            m=pt((e(o,0)+e(i,0))/2,(e(o,1)+e(i,1))/2)+n*.021
            bolt('Bolt_%s_%d'%(tag,c),(m.x*side,m.y,m.z),(n.x*side,n.y,n.z)); c+=1
def ylerp(pts): # y,z on lower side
    return pts
_wheel=[]
def wheel_parts():
    """335/80 R20 with chunky off-road tread; meshes are shared by all four wheels, +X is the outer face"""
    if _wheel: return _wheel
    half=[(.268,.118),(.285,.140),(.32,.158),(.337,.1615),(.340,.1645),(.346,.1645),(.349,.1625),(.37,.1665),(.399,.1672),(.402,.1700),(.408,.1700),(.411,.1674),(.415,.1675),(.440,.165),(.443,.168),(.449,.1675),(.452,.163),(.470,.153),(.484,.138),(.487,.06)]
    tyre=lathe('Tyre',[(a,-b) for a,b in half if a in(.268,.32,.415,.470,.484)]+[(a,b) for a,b in reversed(half) if a not in(.443,.415)],'x',(0,0,0),BLACK,40,caps=False)
    n=32; v=[]; f=[]; st=2*math.pi/n
    def block(poly,r0,r1,tp=.90):
        """poly: (x, angle in pitches); top is tapered"""
        i=len(v); k=len(poly); cx=sum(p[0] for p in poly)/k; ca=sum(p[1] for p in poly)/k
        for rr,t in((r0,1),(r1,tp)):
            for x,a in poly:
                x=cx+(x-cx)*t; a=(ca+(a-ca)*t)*st; v.append((x,rr*math.cos(a),rr*math.sin(a)))
        f.append(tuple(range(i+k,i+2*k))); f.extend((i+q,i+(q+1)%k,i+k+(q+1)%k,i+k+q) for q in range(k))
    for i in range(n):
        for sd in(1,-1):
            o=i+(0 if sd>0 else .5)
            block([(sd*x,o+a) for x,a in((.006,.02),(.040,-.10),(.074,.12),(.074,.62),(.040,.72),(.006,.52))],.480,.510)
            q=len(v); a0,a1=(o+.42)*st,(o+1.06)*st      # shoulder lug wrapping down the sidewall
            for a,b in((a0,1),(a1,-1)):
                for x,rr in((.082,.480),(.086,.509),(.143,.505),(.1625,.470),(.160,.455)):
                    e=a+b*st*(.05 if rr>.5 else 0); v.append((sd*x,rr*math.cos(e),rr*math.sin(e)))
            f.append(tuple(range(q,q+5))); f.append(tuple(range(q+5,q+10))); f.extend((q+j,q+j+1,q+j+6,q+j+5) for j in range(4))
    tread=mesh('Tread',v,f,BLACK)
    rim=lathe('Rim',[(.25,-.135),(.277,-.135),(.277,-.11),(.24,-.09),(.24,.06),(.268,.10),(.279,.128),(.272,.143),(.259,.138),(.252,.115),(.236,.100),(.220,.100),(.215,.126),(.209,.131),(.078,.131),(.076,.127),(.073,.127),(.072,.134),(.068,.137),(0,.137)],'x',(0,0,0),GREEN,40)
    cups=[]
    for i in range(10):
        a=2*math.pi*(i+.5)/10; cups.append(cyl('cup',.0235,.06,'x',(.131,.156*math.cos(a),.156*math.sin(a)),DARK,12))
    bpy.ops.object.select_all(action='DESELECT')
    for c in cups: c.select_set(True)
    bpy.context.view_layer.objects.active=cups[0]; bpy.ops.object.join(); cup=cups[0]
    md=rim.modifiers.new('b','BOOLEAN'); md.object=cup; md.operation='DIFFERENCE'; md.solver='EXACT'
    bpy.context.view_layer.objects.active=rim; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(cup)
    rim.data.set_sharp_from_angle(angle=math.radians(30))
    nv=[];nf=[]
    def nut(y,z,rad,x0,x1,k):
        i=len(nv); nv.extend((x,y+rad*q*math.cos(2*math.pi*j/k),z+rad*q*math.sin(2*math.pi*j/k)) for x,q in((x0,1),(x1-.003,1),(x1,.75)) for j in range(k))
        for l in(0,1): nf.extend((i+l*k+j,i+l*k+(j+1)%k,i+(l+1)*k+(j+1)%k,i+(l+1)*k+j) for j in range(k))
        nf.append(tuple(i+2*k+j for j in range(k)))
    for i in range(10):
        a=2*math.pi*(i+.5)/10; y,z=.156*math.cos(a),.156*math.sin(a); nut(y,z,.016,.10,.122,6); nut(y,z,.008,.12,.136,6)
    for i in range(12):
        a=2*math.pi*i/12; nut(.058*math.cos(a),.058*math.sin(a),.0055,.136,.141,5)
    nuts=mesh('Nuts',nv,nf,DARK)
    text=[]                                                # size and load index, raised by a millimetre
    for start,words in((-52,'335/80 R20'),(18,'149 K'),(52,'TUBELESS'),(128,'335/80 R20'),(198,'149 K'),(232,'TUBELESS')):
        for i,c in enumerate(words):
            if c==' ': continue
            cu=bpy.data.curves.new('c','FONT'); cu.body=c; cu.size=.034; cu.resolution_u=2; cu.extrude=.0011; cu.align_x='CENTER'; q=bpy.data.objects.new('c',cu); bpy.context.scene.collection.objects.link(q)
            a=math.radians(start+i*3.6); s_,c_=math.sin(a),math.cos(a); R_=.364; q.matrix_world=Matrix(((0,0,1,.1664),(c_,s_,0,R_*s_),(-s_,c_,0,R_*c_),(0,0,0,1))); text.append(q)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for q in text: q.select_set(True)
    bpy.context.view_layer.objects.active=text[0]; bpy.ops.object.convert(target='MESH'); text=[q for q in bpy.context.selected_objects]; bpy.context.view_layer.objects.active=text[0]; bpy.ops.object.join(); text=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); text.data.materials.clear(); text.data.materials.append(BLACK); text.name='Tyre_Text'
    for o in(tyre,tread,rim,nuts,text): _wheel.append((o.name,o.data)); bpy.data.objects.remove(o)
    return _wheel
mA=(-A[0],A[1],A[2]); mB=(-B[0],B[1],B[2])
window('Windscreen',[mA,A,B,mB],[(.012,.04),(.988,.04),(.985,.975),(.015,.975)],[(.085,.20),(.915,.20),(.925,.87),(.075,.87)],nb=(12,4),gasket=.005)
def sideplate(name,pts,m,s,t=.015):
    k=len(pts); a=[(s*(sx(z)-.004),y,z) for y,z in pts]; b=[(s*(sx(z)+t),y,z) for y,z in pts]
    return mesh(name,a+b,[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
for s,t in((-1,'L'),(1,'R')):
    q=[A,D,C,B]
    window('Side'+t,q,[(.03,.04),(.97,.04),(.97,.96),(.03,.96)],[(.12,.21),(.87,.21),(.90,.82),(.11,.82)],side=s,nb=(8,3))
    up=[D,BM,E1,C]
    window('Slit'+t,up,[(.10,.345),(.805,.345),(.786,.82),(.093,.82)],[(.148,.44),(.775,.44),(.76,.70),(.15,.70)],side=s,nb=(7,1))
    dl=[(.657,.408),(.216,.408),(-.075,.695),(-.08,1.217),(.657,1.217)]
    sideplate('Door_'+t,dl,GREEN,s,.012).modifiers.new('Bevel','BEVEL').width=.004
    ux=lambda z:1.275-.451*(z-BELT)
    du=[(.657,1.231),(-.08,1.231),(-.08,1.31),(-.055,1.365),(.0,1.395),(.57,1.395),(.63,1.365),(.657,1.31)]; k=len(du)
    mesh('Door_Upper_'+t,[(s*(ux(z)+h*.91),y,z+h*.41) for h in(-.004,.012) for y,z in du],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],GREEN)
    sideplate('Door_Handle_Panel_'+t,[(.273,.845),(-.027,.845),(-.01,.90),(.066,1.108),(.14,1.06),(.215,.98)],GREEN,s,.017)
    tube('Door_Handle_'+t,fillet([(s*1.262,.216,.965),(s*1.305,.20,.96),(s*1.305,.03,.892),(s*1.262,.01,.885)],.02),.013,BLACK)
    cyl('Door_Handle_Hub_'+t,.026,.05,'x',(s*1.27,.01,.885),DARK,14)
    for nm,z in(('Low',.62),('Top',1.30)):
        xx=(ux(z) if z>BELT else sx(z))+.018
        box('Door_Hinge_%s_%s'%(nm,t),(s*xx,.72,z),(.045,.075,.085),GREEN,.006); box('Door_HingeArm_%s_%s'%(nm,t),(s*(xx+.004),.61,z),(.02,.16,.035),GREEN,.004); cyl('Door_HingePin_%s_%s'%(nm,t),.013,.11,'z',(s*(xx+.018),.69,z),DARK,10)
    # add-on armour plates: cross panel, rear upper, rear lower band
    pu=lambda nm,pts,h=.009:mesh(nm+t,[(s*(ux(z)+q*.91),y,z+q*.41) for q in(-.004,h) for y,z in pts],[tuple(range(len(pts))),tuple(range(len(pts),2*len(pts)))]+[(i,(i+1)%len(pts),(i+1)%len(pts)+len(pts),i+len(pts)) for i in range(len(pts))],GREEN,bevel=.003)
    pu('Plate_Cross_',[(-.53,1.232),(-.815,1.232),(-.815,1.64),(-.53,1.64)]); pu('Plate_RearUpper_',[(-.828,1.232),(-2.55,1.232),(-2.57,1.51),(-.828,1.69)],.012)
    pu('Plate_Mid_',[(-.09,1.232),(-.517,1.232),(-.517,1.36),(-.09,1.36)]); pu('Plate_Fore_',[(.96,1.232),(.80,1.232),(.80,1.42),(.90,1.36)],.008)
    sideplate('Plate_RearLower_'+t,[(-.828,1.217),(-2.545,1.217),(-2.45,1.0),(-1.925,1.0),(-1.83,1.105),(-1.68,1.205),(-1.24,1.205),(-1.08,1.125),(-.945,1.0),(-.828,.94)],GREEN,s,.008)
    # rear lifting plate
    pu('Lift_Plate_Rear_',[(-2.425,1.40),(-2.55,1.40),(-2.56,1.52),(-2.52,1.555),(-2.45,1.555),(-2.42,1.52)],.045)
    tube('Lift_Eye_Rear_'+t,[(s*(ux(1.59)+.035),-2.487+.045*math.cos(a*math.pi/8),1.585+.05*math.sin(a*math.pi/8)) for a in range(16)],.014,GREEN,8,closed=True)
    for i,(y,z) in enumerate([(-2.45,1.42),(-2.53,1.42),(-2.49,1.465),(-2.45,1.51),(-2.53,1.51)]): bolt('Bolt_LiftR_%s%d'%(t,i),(s*(ux(z)+.041),y,z+.018),(s*.91,0,.41),.012)
    # arch trims
    for nm,arch,w in(('Front',FA,.085),('Rear',RA,.05)):
        cy=AXLE if nm=='Front' else -AXLE; v=[];f=[]
        for y,z in arch:
            d=Vector((y-cy,z-.5)); d=d.normalized()*w
            v+=[(s*(sx(z)-.01),y,z),(s*(sx(z)+.055),y,z),(s*(sx(z)+.055),y+d.x*.5,z+d.y*.5),(s*(sx(z)-.01),y+d.x,z+d.y)]
        for i in range(len(arch)-1): f+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
        f+=[(0,1,2,3),tuple(4*len(arch)-4+j for j in range(4))]
        mesh('Arch_%s_%s'%(nm,t),v,f,BLACK)
    box('Mudflap_'+t,(s*1.07,-2.165,.33),(.36,.015,.33),BLACK,.003,rot=(math.radians(-6),0,0))
    box('Arch_Brush_'+t,(s*1.262,1.42,1.17),(.03,.46,.09),BLACK,.004); box('Arch_Brush2_'+t,(s*1.262,1.03,1.03),(.03,.36,.09),BLACK,.004,rot=(math.radians(45),0,0))
    # lights
    box('Headlight_Housing_'+t,(s*.80,2.535,.985),(.185,.11,.185),BLACK,.02)
    lathe('Headlight_Bezel_'+t,[(.078,0),(.078,.012),(.070,.014),(.068,.004)],'y',(s*.80,2.588,.985),DARK,32)
    lathe('Headlight_Lens_'+t,[(.070,0),(.055,.010),(.03,.015),(0,.017)],'y',(s*.80,2.590,.985),LAMP,32)
    tube('Headlight_Guard_'+t,fillet([(s*.885,2.47,1.15),(s*.87,2.56,1.15),(s*.74,2.70,1.085),(s*.70,2.69,1.075)],.03),.008,GREEN)
    # lower fender with combined lamp
    v=[(1.075,.775),(.985,.525),(.80,.525),(.745,.70)]; k=4
    mesh('Fender_Lower_'+t,[(s*x,2.10-.12*(x-.745),z) for x,z in v]+[(s*x,1.985,z) for x,z in v],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],GREEN,bevel=.004)
    box('Lamp_Housing_'+t,(s*.885,2.115,.59),(.145,.07,.105),BLACK,.008)
    box('Lamp_Turn_'+t,(s*.916,2.152,.59),(.058,.014,.082),ORANGE,.004); box('Lamp_Park_'+t,(s*.854,2.152,.59),(.058,.014,.082),LAMP,.004)
    box('Side_Turn_'+t,(s*1.244,1.88,1.175),(.03,.11,.045),ORANGE,.006,rot=(0,0,s*math.radians(12)))
    # towing lug and shackle
    box('Tow_Lug_'+t,(s*.457,2.60,.69),(.045,.17,.10),DARK,.012)
    tube('Shackle_'+t,[(s*.457-.045,2.655,.68)]+[(s*.457-.045*math.cos(a*math.pi/8),2.665,.56-.045*math.sin(a*math.pi/8)) for a in range(9)]+[(s*.457+.045,2.655,.68)],.014,GREEN,10)
    cyl('Shackle_Pin_'+t,.012,.14,'x',(s*.457,2.655,.68),DARK,12)
    # lifting eye on a stepped foot
    box('Lift_Foot_'+t,(s*.72,1.915,1.312),(.15,.075,.03),GREEN,.006); box('Lift_Foot2_'+t,(s*.72,1.915,1.334),(.09,.055,.025),GREEN,.006)
    tube('Lift_Eye_'+t,[(s*.72+.043*math.cos(a*math.pi/8),1.915,1.39+.05*math.sin(a*math.pi/8)) for a in range(16)],.015,GREEN,8,closed=True)
    # width marker ball
    cyl('Marker_Stem_'+t,.022,.05,'z',(s*1.11,1.97,1.30),BLACK,16); lathe('Marker_Ball_'+t,[(.032*math.sin(a*math.pi/8),-.032*math.cos(a*math.pi/8)) for a in range(9)],'z',(s*1.11,1.97,1.345),WHITE,16)
    # mirrors on a tube frame
    cyl('Mirror_Post_'+t,.022,.17,'z',(s*.97,1.93,1.365),BLACK,16)
    tube('Mirror_Frame_'+t,fillet([(s*.985,1.93,1.42),(s*.985,1.93,1.685),(s*1.20,1.93,1.685),(s*1.215,1.95,1.50),(s*1.25,1.95,1.43)],.035),.009,BLACK)
    tube('Mirror_Bar_'+t,[(s*.975,1.93,1.44),(s*1.25,1.94,1.435)],.009,BLACK)
    for nm,x,z,w,h in(('Main',1.285,1.58,.165,.27),('Low',1.30,1.345,.20,.155)):
        o=box('Mirror_%s_%s'%(nm,t),(s*x,1.955,z),(w,.075,h),BLACK,.03); o.modifiers['Bevel'].segments=3
        box('Mirror_Glass_%s_%s'%(nm,t),(s*x,1.914,z),(w-.035,.008,h-.035),GLASS,.003)
    # rear corner: smoke launchers, lights
    box('Rear_Module_'+t,(s*.90,-2.66,1.357),(.56,.16,.155),GREEN,.008); box('Rear_Module_Lid_'+t,(s*.90,-2.665,1.440),(.60,.18,.014),GREEN,.003)
    box('Rear_Lamp_'+t,(s*1.03,-2.744,1.355),(.25,.016,.115),BLACK,.004)
    for i,(m_,w_) in enumerate(((ORANGE,.06),(RED,.07),(LAMP,.05))): box('Rear_Lens_%s_%d'%(t,i),(s*(1.115-.075*i),-2.755,1.355),(w_,.012,.095),m_,.003)
    for i in range(3):
        a_=math.radians(42); x_=s*(.76+.155*i); roll=s*math.radians(8*(i-1))
        lathe('Smoke_%s_%d'%(t,i+1),[(.0,-.15),(.046,-.15),(.050,-.135),(.050,-.09),(.054,-.085),(.054,-.03),(.050,-.025),(.050,.105),(0,.105)],'z',(x_,-2.635,1.575),GREEN,20,rot=(-a_,roll,0)); lathe('Smoke_Cap_%s_%d'%(t,i+1),[(0,.10),(.056,.10),(.056,.145),(.045,.155),(0,.155)],'z',(x_,-2.635,1.575),DARK,20,rot=(-a_,roll,0))
        box('Smoke_Bracket_%s_%d'%(t,i+1),(x_,-2.62,1.485),(.05,.09,.09),GREEN,.005)
    for nm,y in(('F',AXLE),('R',-AXLE)):
        wh=bpy.data.objects.new('Wheel_%s%s'%(nm,t),None); wh.empty_display_size=.2; col.objects.link(wh); wh.parent=root; wh.location=(s*TRACK,y,WR); wh.rotation_euler=(0,0,0 if s>0 else math.pi)
        for part,me in wheel_parts():
            o=bpy.data.objects.new('%s_%s%s'%(part,nm,t),me); col.objects.link(o); o.parent=wh
    cyl('Axle_Stub_F'+t,.07,.45,'x',(s*.80,AXLE,WR),DARK,16); cyl('Axle_Stub_R'+t,.07,.45,'x',(s*.80,-AXLE,WR),DARK,16)

# ---- front, rear, roof ----
def flat(name,poly,m,t=.012,bevel=.004):
    """plate from coplanar points, thickness along its outward normal"""
    P=[Vector(p) for p in poly]; n=(P[1]-P[0]).cross(P[2]-P[1]).normalized()
    if n.dot(P[0]-Vector((0,1.6,.8)))<0: n=-n
    k=len(P); return mesh(name,[p-n*.003 for p in P]+[p+n*t for p in P],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
hp=[(1.185,1.992,1.262),(.895,2.468,1.147),(.688,2.468,1.147),(.688,2.655,1.1013)]
flat('Hood_Panel',hp+[(-x,y,z) for x,y,z in reversed(hp)],GREEN,.010); flat('Hood_Lip',[(-.688,2.662,1.097),(.688,2.662,1.097),(.688,2.727,1.036),(-.688,2.727,1.036)],GREEN,.010)
tube('Hood_Hinge_Rod',[(-1.17,1.985,1.278),(1.17,1.985,1.278)],.007,GREEN)
for i in range(7): cyl('Hood_Hinge_%d'%i,.011,.11,'x',(-1.05+.35*i,1.985,1.278),GREEN,12)
tl=math.atan2(.03,.27)
box('Plate_Holder',(0,2.728,.945),(.56,.022,.125),GREEN,.006,rot=(-tl,0,0)); box('Plate_Front',(0,2.742,.945),(.52,.006,.11),WHITE,.002,rot=(-tl,0,0))
wx0=.19; lathe('Winch_Housing_Tube',[(.040,-.10),(.040,.0),(.052,.018),(.066,.018),(.080,.004),(.080,-.10)],'y',(wx0,2.80,.805),GREEN,32)
box('Winch_Housing',(wx0-.012,2.725,.785),(.215,.09,.185),GREEN,.012); cyl('Winch_Bore',.040,.012,'y',(wx0,2.79,.805),BLACK,24)
tube('Winch_Cable',fillet([(wx0,2.77,.805),(wx0-.02,2.86,.79),(wx0-.10,2.87,.70),(-.0,2.80,.655)],.04),.008,STEEL); tube('Winch_Ferrule',[(wx0-.07,2.873,.725),(wx0-.13,2.862,.69)],.014,STEEL,12)
box('Coupling_Block',(-.02,2.66,.665),(.15,.12,.13),GREEN,.012); 
for z in(.63,.70): box('Coupling_Jaw_%d'%(z*100),(-.02,2.755,z),(.10,.10,.025),GREEN,.010)
cyl('Coupling_Pin',.014,.15,'z',(-.02,2.77,.675),DARK,14); tube('Coupling_Lever',[(-.09,2.66,.66),(-.18,2.66,.66)],.011,GREEN); cyl('Coupling_Knob',.018,.02,'x',(-.185,2.66,.66),GREEN,12)
# securing chains and the wire loop (photos 10, 20, 26)
def chain(name,pts,m=STEEL,pitch=.024,w=.0075,r=.0026):
    """links along a path, every second one turned by 90 degrees"""
    P=[Vector(p) for p in pts]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    def at(d):
        i=next((i for i in range(len(P)-1) if d<=L[i+1]),len(P)-2); return P[i].lerp(P[i+1],(d-L[i])/(L[i+1]-L[i]))
    n=max(2,round(L[-1]/pitch)); q=L[-1]/n; v=[]; f=[]
    for k in range(n):
        a,b=at(k*q),at((k+1)*q); d=(b-a).normalized(); s=d.cross(Vector((0,1,0))); s=(s if s.length>.2 else d.cross(X_)).normalized(); t=d.cross(s)
        if k%2: s,t=t,s
        c=(a+b)/2; e=q/2+r; o=len(v); R_=[(e,0),(e*.6,w),(-e*.6,w),(-e,0),(-e*.6,-w),(e*.6,-w)]
        for x,y in R_:
            u=(d*x+s*y).normalized(); v+=[c+d*x+s*y+(u*math.cos(g)+t*math.sin(g))*r for g in(0,math.pi/2,math.pi,-math.pi/2)]
        f+=[(o+i*4+j,o+i*4+(j+1)%4,o+(i+1)%6*4+(j+1)%4,o+(i+1)%6*4+j) for i in range(6) for j in range(4)]
    return mesh(name,v,f,m)
X_=Vector((1,0,0))
for s,t in((-1,'L'),(1,'R')): chain('Chain_Shackle_'+t,fillet([(s*.457-.077,2.655,.682),(s*.457-.079,2.660,.545),(s*.457-.035,2.668,.470),(s*.457+.045,2.668,.478),(s*.457+.079,2.660,.550),(s*.457+.077,2.655,.682)],.03))
chain('Chain_Coupling',fillet([(-.024,2.772,.757),(-.052,2.812,.752),(-.056,2.824,.70),(-.056,2.822,.545),(-.040,2.800,.492),(-.022,2.775,.520),(-.020,2.770,.592)],.018))
tube('Wire_Loop',[(-.190+.034*math.sin(a*math.pi/9)*(1-math.cos(a*math.pi/9))*.75,2.672+.012*math.sin(a*math.pi/9),.555+.105*math.cos(a*math.pi/9)) for a in range(18)],.0017,STEEL,4,closed=True)
# wipers: pivot on the lower frame, blade parked along the glass
def wiper(tag,quad,pu,bu0,bu1,side=1):
    WIPERS[tag]=pu
    p=[Vector(q) for q in quad]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
    if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
    pt=lambda u,v,h:(lambda q:(q.x*side,q.y,q.z))((p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v+n*h)
    cyl('Wiper_Pivot_'+tag,.013,.03,'z',pt(pu,.13,.03),BLACK,12)
    um=(bu0+bu1)/2; tube('Wiper_Arm_'+tag,[pt(pu,.13,.045),pt(pu*.6+um*.4,.20,.050),pt(um,.25,.030)],.006,BLACK,6); tube('Wiper_Blade_'+tag,[pt(bu0,.265,.016),pt(um,.25,.022),pt(bu1,.235,.016)],.006,BLACK,6)
for i,(a,b0,b1) in enumerate(((.37,.09,.31),(.62,.35,.57),(.87,.61,.83))): wiper('F%d'%i,[A,mA,mB,B],a,b0,b1)
for s,t in((-1,'L'),(1,'R')): wiper('S'+t,[A,D,C,B],.72,.30,.60,s)
TAN=(RL[1]-RB[1])/(BELT-.5); NR=Vector((0,-1,-TAN)).normalized()
def rp(x,z,h=0): return Vector((x,RB[1]+(BELT-z)*TAN,z))+NR*h        # point on the sloping rear plate
def rpoly(name,pts,m,t=.012,lift=0,bevel=.004):
    k=len(pts); return mesh(name,[rp(x,z,h) for h in(lift-.004,lift+t) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
rpoly('Rear_Hatch',[(-.31,.70),(-.20,.598),(.36,.598),(.48,.70),(.48,1.12),(.45,1.17),(.40,1.193),(-.29,1.193),(-.31,1.17)],GREEN,.018,bevel=.006)
for z in(1.13,.74): box('Rear_Hatch_Hinge_%d'%(z*100),rp(-.32,z,.025),(.12,.04,.05),GREEN,.006,rot=(math.atan(TAN),0,0))
tube('Rear_Hatch_Handle',fillet([rp(.40,1.10,.015),rp(.40,1.10,.055),rp(.40,.95,.055),rp(.40,.95,.015)],.02),.010,BLACK)
# radiator grille, right side
gx0,gx1,gz0,gz1=.56,1.10,.66,1.06
for nm,p in(('L',[(gx0-.025,gz0-.025),(gx0,gz0-.025),(gx0,gz1+.025),(gx0-.025,gz1+.025)]),('R',[(gx1,gz0-.025),(gx1+.025,gz0-.025),(gx1+.025,gz1+.025),(gx1,gz1+.025)]),('B',[(gx0,gz0-.025),(gx1,gz0-.025),(gx1,gz0),(gx0,gz0)]),('T',[(gx0,gz1),(gx1,gz1),(gx1,gz1+.025),(gx0,gz1+.025)])): rpoly('Grille_Frame_'+nm,p,GREEN,.018,bevel=0)
rpoly('Grille_Back',[(gx0,gz0),(gx1,gz0),(gx1,gz1),(gx0,gz1)],BLACK,.002,bevel=0)
v=[];f=[]
for i in range(16):
    z=gz0+.012+i*(gz1-gz0)/16; j=len(v); v+=[rp(x,z+a,h) for x in(gx0,gx1) for a,h in((0,.003),(.014,.016),(.018,.016),(.004,.003))]; f+=[(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3)]
mesh('Grille_Slats',v,f,GREEN)
rpoly('Rear_Bracket_Plate',[(.66,1.19),(1.16,1.19),(1.10,1.10),(.93,.98),(.86,.98)],GREEN,.03)
# left panel with number plate
rpoly('Rear_Panel_Left',[(-1.055,.575),(-.485,.575),(-.485,.955),(-1.075,.955)],GREEN,.010)
rpoly('Plate_Rear_Holder',[(-1.040,.625),(-.500,.625),(-.500,.755),(-1.040,.755)],GREEN,.008,.010); rpoly('Plate_Rear',[(-1.030,.635),(-.510,.635),(-.510,.745),(-1.030,.745)],WHITE,.004,.018,0)
for i,x in enumerate((-.92,-.64)): box('Plate_Lamp_%d'%i,rp(x,.80,.03),(.10,.05,.04),BLACK,.006,rot=(math.atan(TAN),0,0))
tube('Rear_Panel_Handle',fillet([rp(-.92,1.02,0),rp(-.92,1.02,.045),rp(-.74,1.02,.045),rp(-.74,1.02,0)],.02),.008,GREEN)
for s,t in((-1,'L'),(1,'R')):
    c=rp(s*1.115,.60,.030); cyl('Rear_Reflector_'+t,.045,.022,'y',c,RED,24)
box('Rear_FogLamp',rp(-.62,.515,.025),(.12,.05,.07),BLACK,.006); box('Rear_FogLens',rp(-.645,.515,.052),(.05,.01,.055),RED,.002)
v=[(-.45,.60),(-.19,.60),(-.19,.44)]+[(-.32+.13*math.cos(a),.44-.10*math.sin(a)) for a in(math.pi*q/8 for q in range(1,8))]+[(-.45,.44)]; k=len(v)
mesh('Convoy_Shield',[(x,y,z) for y in(-2.335,-2.323) for x,z in v],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],GREEN)
# convoy marker (Leitkreuz, photo 12): raised rim, bolted top edge, white cross in four arms, lamp in the middle behind an X-shaped guard
CX,CZ,CY=-.32,.47,-2.335                                  # centre of the cross, outer face of the plate
tube('Convoy_Rim',[(x,CY-.001,z) for x,z in v[1:]+v[:1]],.0045,GREEN,6); box('Convoy_Top',(CX,CY-.004,.594),(.264,.012,.014),GREEN,.002)
for i in range(6): cyl('Convoy_Rivet_%d'%i,.0045,.006,'y',(CX-.115+.046*i,CY-.011,.594),STEEL,8)
_a=[(-.026,.030,.026,.112),(-.026,-.112,.026,-.030),(-.112,-.026,-.030,.026),(.030,-.026,.112,.026)]; _v=[]; _f=[]
for x0,z0,x1,z1 in _a:
    j=len(_v); _v+=[(CX+x,y,CZ+z) for y in(CY-.003,CY+.001) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))]; _f+=[(j,j+1,j+2,j+3),(j+7,j+6,j+5,j+4)]+[(j+q,j+(q+1)%4,j+(q+1)%4+4,j+q+4) for q in range(4)]
mesh('Convoy_Cross',_v,_f,WHITE)
lathe('Convoy_Lamp',[(0,-.040),(.012,-.040),(.021,-.034),(.024,-.026),(.024,-.008),(.029,-.006),(.029,.001),(0,.001)],'y',(CX,CY,CZ),GREEN,20)
lathe('Convoy_Lamp_Window',[(.0245,-.024),(.0252,-.022),(.0252,-.012),(.0245,-.010)],'y',(CX,CY,CZ),LAMP,20,caps=False)
for q in range(4):
    c,n_=math.cos(math.radians(45+90*q)),math.sin(math.radians(45+90*q)); at=lambda r,h:(CX+r*c,CY-h,CZ+r*n_)
    tube('Convoy_Guard_%d'%q,fillet([at(.084,0),at(.074,.034),at(.030,.050),at(.0,.050)],.010),.0038,GREEN,6); cyl('Convoy_Guard_Foot_%d'%q,.008,.004,'y',at(.084,.002),GREEN,10)
cyl('Convoy_Guard_Hub',.011,.007,'y',(CX,CY-.050,CZ),GREEN,14)
box('Tow_Hitch_Mount',(.08,-2.27,.56),(.30,.10,.14),GREEN,.010); box('Tow_Hitch',(.08,-2.36,.56),(.12,.14,.09),DARK,.012); cyl('Tow_Hitch_Pin',.018,.17,'z',(.08,-2.39,.57),DARK,12)
for i,x in enumerate((-.4698,.50)): tube('Rear_Tow_Eye_%d'%i,[(x,-2.30+.045*math.cos(a*math.pi/6),.53+.045*math.sin(a*math.pi/6)) for a in range(12)],.0135,GREEN,8,closed=True)
def hatch(tag,x,y,r0,r1,z):
    lathe('Hatch_Ring_'+tag,[(r1-.01,0),(r0,0),(r0-.015,.045),(r1+.005,.055),(r1-.012,.055),(r1-.012,-.075)],'z',(x,y,z),GREEN,40,caps=False)      # the inner wall lines the roof opening
    lathe('Hatch_Lid_'+tag,[(0,.01),(r1-.012,.01),(r1-.012,.065),(r1-.05,.082),(r1*.55,.092),(0,.094)],'z',(x,y,z),GREEN,40)
    box('Hatch_Hinge_'+tag,(x+.10,y-r1-.01,z+.07),(.26,.09,.05),GREEN,.010); cyl('Hatch_Spring_'+tag,.032,.24,'x',(x+.10,y-r1-.035,z+.085),DARK,16)
    tube('Hatch_Grip_'+tag,fillet([(x-.08,y+r1*.45,z+.085),(x-.08,y+r1*.45,z+.125),(x+.08,y+r1*.45,z+.125),(x+.08,y+r1*.45,z+.085)],.02),.008,DARK)
hatch('Driver',0,1.10,.30,.255,1.742); hatch('Commander',-.46,.08,.40,.31,1.735)
rx=lambda y:.69+(1.045-.69)*(1.555-y)/(1.555-.69) if y>.69 else 1.045
def zr(y): return 1.76-(.025*(1.555-y)/.865) if y>.69 else (1.735 if y>-.83 else 1.735-(.185)*(-.83-y)/1.76)
def rplate(name,pts,m,t=.012,lift=0,bevel=.004):
    k=len(pts); return mesh(name,[(x,y,zr(y)+h) for h in(lift-.006,lift+t) for x,y in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
rplate('Roof_Seam',[(-1.02,.70),(1.02,.70),(1.02,.67),(-1.02,.67)],GREEN,.010)
n_=0
for s in(-1,1):
    for y in(1.45,1.25,1.05,.85,.50,.25,0,-.25,-.50,-.75): bolt('Bolt_Roof_%d'%n_,(s*(rx(y)-.03),y,zr(y)),(0,0,1),.011); n_+=1
for i in range(7): bolt('Bolt_RoofF_%d'%i,(-.57+.19*i,1.52,1.758),(0,0,1),.011)
# engine deck: left cover over the mast bay, centre covers, raised cooler box on the right
sl=math.atan2(.185,1.76)
rplate('Deck_Cover_Left',[(-1.02,-.90),(-.60,-.90),(-.60,-1.72),(-1.02,-1.72)],GREEN,.028); rplate('Deck_Cover_Mid',[(-.57,-.90),(.18,-.90),(.18,-2.30),(-.57,-2.30)],GREEN,.018); rplate('Deck_Cover_LeftRear',[(-1.02,-1.75),(-.60,-1.75),(-.60,-2.45),(-1.02,-2.45)],GREEN,.018)
for i,(x,y) in enumerate(((-.81,-1.08),(-.81,-1.95),(-.20,-2.05))): tube('Deck_Handle_%d'%i,fillet([(x,y-.09,zr(y)+.02),(x,y-.09,zr(y)+.075),(x,y+.09,zr(y)+.085),(x,y+.09,zr(y)+.02)],.02),.009,GREEN)
def slab(name,x0,x1,y0,y1,h0,h1,m,ins=.0,bevel=.006):
    v=[(x,y,zr(y)-.006) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]+[(x,y,zr(y)+h) for x,y,h in((x0+ins,y0-ins,h0),(x1-ins,y0-ins,h0),(x1-ins,y1+ins,h1),(x0+ins,y1+ins,h1))]
    return mesh(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bevel=bevel)
slab('Cooler_Box',.24,1.00,-.95,-2.40,.10,.15,GREEN,.03); slab('Cooler_Mesh',.32,.92,-1.05,-2.30,.108,.156,DARK,0,.0)
v=[];f=[]
def bar(x0,y0,x1,y1,w=.006):
    h=lambda y:zr(y)+.112+.048*(-1.05-y)/1.25
    j=len(v); dx,dy=((w,0) if x0==x1 else (0,w)); v.extend([(x0-dx,y0-dy,h(y0)),(x0+dx,y0+dy,h(y0)),(x1+dx,y1+dy,h(y1)),(x1-dx,y1-dy,h(y1))]); f.append((j,j+1,j+2,j+3))
for i in range(13): bar(.33+.58*i/12,-1.06,.33+.58*i/12,-2.29)
for i in range(26): bar(.32,-1.06-1.23*i/25,.92,-1.06-1.23*i/25)
mesh('Cooler_Mesh_Bars',v,f,GREEN)
rplate('Rear_Deck_Rail',[(-.95,-2.50),(.95,-2.50),(.95,-2.56),(-.95,-2.56)],GREEN,.03)
box('Stowage_Bin',(-.30,-1.24,1.80),(.50,.56,.20),BLACK,.02,rot=(sl,0,0)); box('Stowage_Lid',(-.30,-1.24,1.915),(.56,.62,.045),BLACK,.015,rot=(sl,0,0))
for i,y in enumerate((-1.08,-1.24,-1.40)): box('Stowage_Strap_%d'%i,(-.30,y,1.92-(y+1.24)*-.105),(.575,.03,.055),GREEN,.003,rot=(sl,0,0))
for s,(x,y) in(('L',(-.66,-1.58)),('R',(.12,-1.0))):
    zb=zr(y); box('Antenna_Foot_'+s,(x,y,zb+.035),(.12,.12,.07),GREEN,.008)
    lathe('Antenna_Spring_'+s,[(.0,0)]+[(.026+.006*(q%2),.014*q) for q in range(11)]+[(.012,.16),(0,.16)],'z',(x,y,zb+.07),BLACK,14)
    lathe('Antenna_Rod_'+s,[(.009,0),(.007,.9),(.004,2.0)],'z',(x,y,zb+.22),GREEN,6)
# observation equipment (lowered), left side
mx,my=-.80,-.70
def prof(name,x0,x1,pts,m,bevel=.006):   # (y,z) outline between two x
    k=len(pts); return mesh(name,[(x,y,z) for x in(x0,x1) for y,z in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
box('Mast_Plate',(mx,my,1.745),(.40,.40,.02),GREEN,.003); box('Mast_Housing',(mx,my,1.82),(.30,.30,.14),GREEN,.010); box('Mast_Housing_Front',(mx+.02,my+.18,1.81),(.20,.07,.12),GREEN,.008)
for i in(-1,1): box('Mast_Latch_%d'%(i+1),(mx-.155,my+i*.09,1.79),(.015,.05,.07),GREEN,.003)
cyl('Mast_Bearing',.095,.035,'z',(mx,my,1.905),DARK,28)
yy=my-.05; arch_=[(yy+.095*math.cos(a),2.185+.095*math.sin(a)) for a in(math.pi*q/10 for q in range(11))]
prof('Sensor_Yoke',mx-.155,mx-.03,[(yy+.095,1.925)]+arch_+[(yy-.095,1.925)],GREEN); box('Sensor_Yoke_Foot',(mx+.01,yy+.01,1.965),(.18,.20,.08),GREEN,.010)
hx,hy=mx+.115,my-.04
box('Sensor_Head',(hx,hy,2.21),(.265,.35,.31),GREEN,.010); prof('Sensor_Hood',hx-.14,hx+.14,[(hy+.20,2.365),(hy+.20,2.38),(hy-.17,2.375),(hy-.17,2.36)],GREEN,.003); box('Sensor_Face',(hx,hy+.178,2.21),(.245,.012,.29),DARK,.004)
for nm,x,z,q in(('Thermal',-.03,2.285,.064),('Day',-.065,2.145,.042),('Laser',.055,2.135,.030),('Aux',.055,2.195,.018)):
    lathe('Lens_Ring_'+nm,[(q,0),(q+.010,0),(q+.010,.018),(q,.022),(q-.004,.006)],'y',(hx+x,hy+.182,z),BLACK,28,caps=False); cyl('Lens_'+nm,q,.004,'y',(hx+x,hy+.189,z),GLASS,28)
cyl('Sensor_Pivot',.05,.03,'x',(mx-.17,yy,2.185),GREEN,24); tube('Sensor_Handle',fillet([(hx,hy-.07,2.365),(hx,hy-.05,2.41),(hx,hy+.05,2.41),(hx,hy+.07,2.365)],.02),.007,GREEN)
# remote weapon station, right side
wx,wy=.50,.44
lathe('WS_Base',[(0,0),(.33,0),(.33,.03),(.29,.045),(.29,.075),(.25,.085),(0,.085)],'z',(wx,wy,1.735),GREEN,44)
for i in range(12): bolt('Bolt_WS_%d'%i,(wx+.31*math.cos(i*math.pi/6),wy+.31*math.sin(i*math.pi/6),1.765),(0,0,1),.010)
arm=[(wy-.17,1.82),(wy+.03,1.82),(wy+.04,2.090),(wy+.0,2.150),(wy-.10,2.150),(wy-.15,1.980)]
prof('WS_Arm_L',wx-.15,wx-.10,arm,GREEN); prof('WS_Arm_R',wx+.10,wx+.15,arm,GREEN); box('WS_Column',(wx,wy-.07,1.90),(.22,.17,.17),GREEN,.010)
box('WS_Cradle',(wx,wy+.08,2.060),(.17,.42,.05),GREEN,.006); box('WS_Top_Cover',(wx,wy+.03,2.225),(.20,.42,.035),GREEN,.010)
for i in(-1,1): box('WS_Cover_Post_%d'%(i+1),(wx+i*.085,wy-.12,2.160),(.02,.07,.12),GREEN,.003); box('WS_Front_Post_%d'%(i+1),(wx+i*.085,wy+.19,2.140),(.02,.03,.16),GREEN,.003); tube('WS_Recoil_%d'%(i+1),[(wx+i*.06,wy+.12,2.095),(wx+i*.06,wy+.34,2.095)],.016,DARK,10)
box('WS_Receiver',(wx,wy+.08,2.135),(.075,.46,.10),DARK,.008); box('WS_Feed_Cover',(wx,wy+.07,2.195),(.085,.24,.03),DARK,.006)
lathe('WS_Barrel_Jacket',[(0,0),(.030,0),(.030,.20),(.022,.22),(0,.22)],'y',(wx,wy+.31,2.145),DARK,16); lathe('WS_Barrel',[(0,0),(.013,0),(.013,.30),(.020,.305),(.020,.37),(.010,.37),(.010,.34),(0,.34)],'y',(wx,wy+.53,2.145),DARK,14)
box('WS_Ammo_Box',(wx-.235,wy+.10,2.000),(.13,.20,.28),GREEN,.010,rot=(math.radians(14),0,0)); box('WS_Ammo_Lid',(wx-.235,wy+.065,2.145),(.14,.21,.02),GREEN,.004,rot=(math.radians(14),0,0)); prof('WS_Feed_Chute',wx-.17,wx-.04,[(wy+.02,2.130),(wy+.12,2.130),(wy+.12,2.160),(wy+.02,2.160)],DARK,.003)
box('WS_Optic',(wx+.27,wy+.06,2.080),(.19,.30,.19),GREEN,.012); box('WS_Optic_Mount',(wx+.165,wy+.02,2.060),(.05,.12,.10),GREEN,.005); prof('WS_Optic_Hood',wx+.17,wx+.37,[(wy+.27,2.175),(wy+.27,2.185),(wy-.05,2.185),(wy-.05,2.175)],GREEN,0)
lathe('WS_Lens_Ring',[(.05,0),(.064,0),(.064,.02),(.05,.024)],'y',(wx+.27,wy+.212,2.090),BLACK,28,caps=False); cyl('WS_Lens',.05,.004,'y',(wx+.27,wy+.216,2.090),GLASS,28)
tube('WS_Cable',fillet([(wx+.12,wy-.14,2.080),(wx+.12,wy-.26,2.040),(wx+.12,wy-.27,1.90),(wx+.12,wy-.24,1.81)],.06),.010,BLACK)
for i in range(4): cyl('Roof_Smoke_%d'%i,.024,.13,'z',(wx-.20+.11*i,wy-.60,1.80),DARK,12,rot=(math.radians(-10),0,0))
for s,t in((-1,'L'),(1,'R')):
    m_=[(450,718),(545,716),(542,845),(537,950),(530,1100),(1010,713),(1160,736),(1315,708),(1003,840),(1155,836),(1310,833),(995,967),(1148,965),(1300,962),(838,1096),(990,1093),(1145,1093),(1297,1090),(620,708),(770,706),(935,706),(615,838),(738,838),(765,905),(925,905),(765,1062),(445,632),(490,658),(415,660),(630,600),(768,597),(918,597),(770,648),(937,645),(968,580),(1086,580),(985,652),(1090,652),(1195,650),(630,437),(740,437),(850,437),(962,435),(1100,432),(1228,480),(1330,478),(1235,636),(1337,634)]
    e_=[(328,565),(486,563),(647,596),(805,594),(965,625),(1125,623),(333,733),(492,731),(652,730),(810,729),(968,728),(1128,726),(1287,723),(360,813),(470,790),(835,785),(968,783),(1125,781),(1252,780),(357,878),(963,880),(1122,880),(1215,882)]
    for i,(y,z) in enumerate([(1.736-.001876*a,2.468-.001876*b) for a,b in m_]+[(-.274-.001742*a,2.558-.001742*b) for a,b in e_]):
        if z>BELT+.005: h=.012 if y<-.828 else (.009 if y<-.53 or (y>.80) else (.012 if -.08<y<.657 and z<1.395 else (.009 if -.517<y<-.09 and z<1.36 else 0))); p=(s*(1.275-.451*(z-BELT)+h*.91),y,z+h*.41); n=(s*.91,0,.41)
        else: h=.012 if -.08<y<.657 else (.008 if y<-.828 and z>.95 else 0); p=(s*(sx(z)+h),y,z); n=(s,0,-.07)
        bolt('Bolt_Hull_%s%d'%(t,i),p,n,.0125)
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
tw=sum(len(p.vertices)-2 for _,me in _wheel for p in me.polygons); print('TRIS per wheel',tw)
print('DIMS',[round(b-a,3) for a,b in zip(lo,hi)],'lowest',round(lo[2],3),'tris',tri,'objects',len(col.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'fennek_detail.blend'))
