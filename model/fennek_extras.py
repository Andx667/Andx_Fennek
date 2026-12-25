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
point('Muzzle_MG3',(tx,y0+.79,Z0),mount,L90); point('Muzzle_M2',(tx,y0+1.27,Z0),mount,L90)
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
