"""Alternative weapons (MG3, M2) and the fitted camouflage cover. Executed by build_fennek_functional.py in its namespace; both sets are hidden by default."""
import random
WPN=bpy.data.collections.new('Weapons_Alternative'); COV=bpy.data.collections.new('Cover'); SKIPCOVER=os.environ.get('SKIP_COVER')      # quick test builds
for c in(WPN,COV): sc.collection.children.link(c); c.hide_render=True
_e0=set(O); y0=ty+.28                                    # y0 = weapon mount
def slots(tag,x,zc,ys,l,w,h,m=BLACK):
    """dark cooling slots on both sides and on top of a barrel jacket"""
    for i,y in enumerate(ys):
        for s in(-1,1): box('%s_Slot_%d_%d'%(tag,i,s+1),(tx+s*w/2,y,zc),(.004,l,h*.42),m,.0015)
        box('%s_Slot_T_%d'%(tag,i),(tx,y,zc+h/2),(w*.42,l,.004),m,.0015)
Z0=GZ+.005
mat('Brass',(.45,.28,.08),.35,1); GUNSET=('M2','MG3'); exec(compile(open(os.path.join(_h,'fennek_guns.py'),encoding='utf-8').read(),'fennek_guns.py','exec'))
bpy.context.view_layer.update()
# same order every time: the textures of the guns depend on it
_w=sorted((o for o in set(O)-_e0 if o.type=='MESH'),key=lambda o:o.name); attach(mount,*[o.name for o in _w])
for o in _w: col.objects.unlink(o); WPN.objects.link(o)
point('Muzzle_MG3',(tx,y0+.79,Z0),mount,L90); point('Muzzle_M2',(tx,y0+1.198,Z0),mount,L90)
# fitted camouflage cover: hull skin lifted 4 cm, open around everything that must stay free
COVER=mat('Camo_Cover',(.08,.11,.05),.95); bpy.context.view_layer.update()
def aabb(pats,g):
    r=[]
    for o in O:
        if o.type=='MESH' and any(o.name.startswith(p) for p in pats): c=[o.matrix_world@Vector(q) for q in o.bound_box]; r.append((o.name,[min(q[i] for q in c)-g for i in range(3)],[max(q[i] for q in c)+g for i in range(3)]))
    return r
FREE=aabb(['Headlight','Lamp_Housing','Side_Turn','Rear_Lamp','Plate_Holder','Plate_Rear_Holder','Plate_Lamp','Rear_Reflector','Rear_Fog','Rear_Camera','Hatch_Ring','Hatch_Hinge','Lift_Eye','Lift_Foot','Mirror_Post','Marker_','Barrel_Rest','Roof_Smoke','Smoke_Bracket','Winch_Housing','Shackle_','Tow_Lug','Coupling','Rear_Tow_Eye','Tow_Hitch','Mast_Rim','Antenna_Foot','Door_Handle','Grille_','Cooler_','Stowage_Bin','Rear_Module','WS_Turntable','Rear_Hatch_Handle'],.025)
def cover(name,src,parent):
    if SKIPCOVER: return
    b=bmesh.new(); b.from_mesh(src.data); b.transform(src.matrix_world); b.normal_update()
    bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index!=0 or f.normal.z<-.35 or f.calc_center_median().z<.45],context='FACES')
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=.001); bmesh.ops.triangulate(b,faces=b.faces)
    for _ in range(9):
        e=[e for e in b.edges if e.calc_length()>.13]
        if not e: break
        bmesh.ops.subdivide_edges(b,edges=e,cuts=1); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
    for n,lo,hi in FREE:
        for i in range(3):
            for q,sg in((lo[i],-1),(hi[i],1)):
                F_=[f for f in b.faces if all(min(v.co[j] for v in f.verts)<hi[j]+1e-4 and max(v.co[j] for v in f.verts)>lo[j]-1e-4 for j in range(3))]
                if F_: bmesh.ops.bisect_plane(b,geom=list({*F_,*(e for f in F_ for e in f.edges),*(v for f in F_ for v in f.verts)}),plane_co=[q if j==i else 0 for j in range(3)],plane_no=[1 if j==i else 0 for j in range(3)],dist=.002)
        bmesh.ops.delete(b,geom=[f for f in b.faces if all(lo[j]<f.calc_center_median()[j]<hi[j] for j in range(3))],context='FACES')
    bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.004); b.normal_update(); rn=random.Random(3)
    D_={v:v.normal*(.040+(.012*(.5+.5*math.sin(v.co.y*9.1+v.co.z*7.3)*math.sin(v.co.x*8.3-v.co.z*5.7))+rn.uniform(0,.004) if not v.is_boundary else -.012)) for v in b.verts}
    for v,d_ in D_.items(): v.co+=d_
    bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(COVER)
    for p_ in me.polygons: p_.use_smooth=True; p_.material_index=0
    o=O.new(name,me); COV.objects.link(o); o.parent=root; print('COVER',name,'tris',len(me.polygons)); 
    if parent: 
        w=o.matrix_world.copy(); o.parent=parent; o.matrix_parent_inverse=parent.matrix_world.inverted(); o.matrix_world=w
    return o
cover('Cover_Body',hull,None)
for t in 'LR': cover('Cover_Door_'+t,leaf[t],O['Pivot_Door_'+t])

# window covers against reflections (photos 00, 01, 08, 09, 20): dark mesh with a vinyl border and eyelets, bulged over the wipers
VINYL=mat('Cover_Vinyl',(.036,.037,.040),.6); NET_O=mat('Window_Mesh',(.03,.03,.032),.9); NET_I=mat('Window_Mesh_In',(.03,.03,.032),.9)
def window_covers():
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); v=[]; f=[]; ms=[]; uv=[]
    for tag,(qd,o,side) in WINDOWS.items():
        p=[Vector(q) for q in qd]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized()
        if n.dot((p[0]+p[2])/2-Vector((0,0,.9)))<0: n=-n
        W_,H__=(p[1]-p[0]).length*(o[1][0]-o[0][0]),(p[3]-p[0]).length*(o[3][1]-o[0][1]); piv=[u for t,u in WIPERS.items() if t[0]==('F' if tag=='Windscreen' else 'S' if tag.startswith('Side') else '-') and (t[0]=='F' or t[1]==tag[-1])]
        bx=.055 if not tag.startswith('Slit') else .040; bt=bx/H__; bb=(.085 if piv else bx)/H__; bx/=W_; piv=[(u-o[0][0])/(o[1][0]-o[0][0]) for u in piv]
        S_=[0,bx*.35,bx]+[1-bx,1-bx*.35,1]; T_=[0,bb*.3,bb*.65,bb]+[1-bt,1-bt*.35,1]
        for u in piv: S_+=[u+d/W_ for d in(-.034,-.026,-.013,0,.013,.026,.034)]
        k=round((1-2*bx)*W_/.075); S_+=[c for c in(bx+(1-2*bx)*i/k for i in range(1,k)) if all(abs(c-u)*W_>.045 for u in piv)]
        k=round((1-bt-bb)*H__/(.045 if piv else .07)); T_+=[bb+(1-bt-bb)*i/k for i in range(1,k)]; S_.sort(); T_.sort()
        def pt(s,t,dh=0):
            if piv and t<bb*.95: t+=max((1-ss(.012,.028,abs(s-u)*W_)) for u in piv)*(1-t/(bb*.95))*.068/H__      # notches for the wiper pivots
            a=[o[0][j]*(1-s)*(1-t)+o[1][j]*s*(1-t)+o[2][j]*s*t+o[3][j]*(1-s)*t for j in(0,1)]; u_,v_=a
            h=.024+.008*min(1,min(s*W_,(1-s)*W_,t*H__,(1-t)*H__)/.015)+.0016*(1+math.sin(s*W_*31+t*9)*math.sin(t*H__*23+s*5))
            if piv: h+=.032*ss(.045,.115,v_)*(1-ss(.30,.52,v_))*(ss(.012,.07,u_)*(1-ss(.93,.988,u_)) if tag=='Windscreen' else ss(.10,.27,u_)*(1-ss(.76,.90,u_)))
            q=(p[0]*(1-u_)+p[1]*u_)*(1-v_)+(p[3]*(1-u_)+p[2]*u_)*v_+n*(h+dh); return Vector((q.x*side,q.y,q.z))
        nx,ny=len(S_),len(T_); b0=len(v); N_=Vector((n.x*side,n.y,n.z))
        for dh in(0,-.002): v+=[pt(s,t,dh) for t in T_ for s in S_]; uv+=[(s*W_/.032,t*H__/.032) for t in T_ for s in S_]
        ix=lambda i,j,l:b0+l*nx*ny+j*nx+i; q=(v[ix(1,0,0)]-v[b0]).cross(v[ix(0,1,0)]-v[b0]).dot(N_)>0
        def face(a,m): f.append(tuple(a)); ms.append(m)
        for j in range(ny-1):
            for i in range(nx-1):
                net=bx-1e-6<=S_[i] and S_[i+1]<=1-bx+1e-6 and bb-1e-6<=T_[j] and T_[j+1]<=1-bt+1e-6
                a=[ix(i,j,0),ix(i+1,j,0),ix(i+1,j+1,0),ix(i,j+1,0)]; b=[c+nx*ny for c in a]
                face(a if q else a[::-1],1 if net else 0); face(b[::-1] if q else b,2 if net else 0)
        rim=[(i,0) for i in range(nx-1)]+[(nx-1,j) for j in range(ny-1)]+[(i,ny-1) for i in range(nx-1,0,-1)]+[(0,j) for j in range(ny-1,0,-1)]
        for a,b in zip(rim,rim[1:]+rim[:1]):
            c=[ix(*a,0),ix(*a,1),ix(*b,1),ix(*b,0)]; face(c if q else c[::-1],0)
        # eyelets in the middle of the border
        P_=[]
        for a,b,l in(((bx*.5,bb*.62),(1-bx*.5,bb*.62),W_),((1-bx*.5,bb*.62),(1-bx*.5,1-bt*.5),H__),((1-bx*.5,1-bt*.5),(bx*.5,1-bt*.5),W_),((bx*.5,1-bt*.5),(bx*.5,bb*.62),H__)):
            k=max(1,round(l/.19)); P_+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
        for s,t in P_:
            if any(abs(s-u)*W_<.045 and t<.3 for u in piv): continue
            e1=(pt(s+.004,t)-pt(s-.004,t)).normalized(); e2=(pt(s,t+.004)-pt(s,t-.004)); e3=e1.cross(e2).normalized(); e3=e3 if e3.dot(N_)>0 else -e3; e2=e3.cross(e1); c=pt(s,t); k=len(v)
            for r_,h_ in((.0105,.0002),(.0090,.0022),(.0050,.0022),(.0045,.0008)): v+=[c+(e1*math.cos(g*math.pi/4)+e2*math.sin(g*math.pi/4))*r_+e3*h_ for g in range(8)]; uv+=[(0,0)]*8
            for r_ in range(3): 
                for g in range(8): face((k+r_*8+g,k+r_*8+(g+1)%8,k+r_*8+8+(g+1)%8,k+r_*8+8+g),3)
            face([k+24+g for g in range(8)],0)
    me=bpy.data.meshes.new('Cover_Windows'); me.from_pydata(v,[],f); me.update()
    for m in(VINYL,NET_O,NET_I,STEEL): me.materials.append(m)
    L_=me.uv_layers.new(name='UVMap').data
    for g,m in zip(me.polygons,ms):
        g.material_index=m; g.use_smooth=True
        for l in g.loop_indices: L_[l].uv=uv[me.loops[l].vertex_index]
    w=O.new('Cover_Windows',me); COV.objects.link(w); w.parent=root; print('COVER windows',len(me.polygons))
window_covers()
