"""The guns: M2, MG3, MG5 and GMW with cover, bolt, handle, barrel and belt as parts of their own. Executed by build_guns.py (the models of the game), build_fennek_functional.py (stand-ins for checks and pictures) and preview_guns.py.
Needs the helpers of build_fennek_detail.py and tx (centre line), GZ (bore of the GMW), y0 (weapon mount). Bore axis = +Y, belts come in from the left (-X).
The guns are models from Sketchfab under CC BY 4.0, prepared by third_party/prepare_guns.py: MG3 by kingstonlee96, MG5 by DU1701, M2 by haoliu95, GMW by ScurvyWoof. Cradle, buffers and solenoids are ours.
Names: <gun>_Cover_, _Handle_, _Bolt_, _Barrel_, _Round_nn, _Link_nn have a bone each, _Cradle_ stays with the station, all others slide in the cradle with every shot."""
gmat=lambda n,*a: bpy.data.materials.get(n) or mat(n,*a)      # this file runs several times
GB=gmat('Gun_Black',(.020,.021,.023),.46,.55); GS=gmat('Gun_Steel',(.16,.16,.155),.34,1); GP=gmat('Gun_Polymer',(.016,.016,.016),.72); GT=gmat('Gun_Tan',(.33,.215,.095),.62)
CB=gmat('Gun_Brass',(.50,.31,.10),.30,1); CC=gmat('Gun_Copper',(.42,.17,.08),.34,1); CG=gmat('Gun_Round',(.07,.085,.03),.5)
def sect(name,y_0,y_1,pts,m,bevel=.0015):
    """(x,z) outline between two y"""
    k=len(pts); return mesh(name,[(x,y,z) for y in(y_0,y_1) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
def rbox(w,h,r,n=3,cx=0,cz=0):
    """outline of a rounded rectangle"""
    return [(cx+sx_*(w/2-r)+r*math.cos(a),cz+sz_*(h/2-r)+r*math.sin(a)) for sx_,sz_,q in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in((q+i/n)*math.pi/2 for i in range(n+1))]
def perf(name,surf,nu,nv,du,dv,hole,m,depth=.003,stagger=False,skip=()):
    """sheet with real holes: surf(u,v,d) gives the point at depth d; hole=(half length u, half length v, corner radius); without a radius the ends are round"""
    v=[];f=[]; sq=[(1,0),(1,.5),(1,1),(.5,1),(0,1),(-.5,1),(-1,1),(-1,.5),(-1,0),(-1,-.5),(-1,-1),(-.5,-1),(0,-1),(.5,-1),(1,-1),(1,-.5)]; hu,hv=hole[:2]; r=hole[2] if len(hole)>2 else min(hu,hv)
    for j in range(nv):
        for i in range(nu):
            cu=(i+.5+(.5 if stagger and j%2 else 0))*du; cv=(j+.5)*dv; k=len(v); full=(i,j) in skip
            for a,b in sq: v.append(surf(cu+a*du/2,cv+b*dv/2,0))
            if full: f.append(tuple(range(k,k+16))); continue
            H=[]
            for q in range(16):
                c,s=math.cos(q*math.pi/8),math.sin(q*math.pi/8); H.append((cu+c*r+(hu-r)*(0 if abs(c)<1e-6 else math.copysign(1,c)),cv+s*r+(hv-r)*(0 if abs(s)<1e-6 else math.copysign(1,s))))
            for d in(0,depth): v+=[surf(a,b,d) for a,b in H]
            for q in range(16): p=(q+1)%16; f+=[(k+q,k+p,k+16+p,k+16+q),(k+16+q,k+16+p,k+32+p,k+32+q)]
    o=mesh(name,v,f,m); return o
def outward(o,axis):
    """recalculated normals of an open sheet may point inwards: turn them away from the axis"""
    s=sum((p.center-axis(p.center)).dot(p.normal)*p.area for p in o.data.polygons)
    if s<0: o.data.flip_normals()
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o
def round_belt(p,pts,cal,n0=0):
    """linked cartridges lying across the belt; pts = (x,z) of every round, y = rear end of the cases"""
    y,L_,R,B_=cal; nk=R*.62
    for i,(x,z) in enumerate(pts):
        lathe('%s_Round_%d'%(p,i+n0),[(0,0),(R*.86,0),(R,.0015),(R*.97,L_*.76),(nk,L_*.86),(nk,L_)],'y',(x,y,z),CB,10); lathe('%s_Tip_%d'%(p,i+n0),[(nk*.94,L_),(nk*.9,L_+(B_-L_)*.35),(nk*.5,L_+(B_-L_)*.8),(0,B_)],'y',(x,y,z),CC,8)
        for q,(a,b) in enumerate(((.22,.40),(.52,.66))): lathe('%s_Link_%d_%d'%(p,i+n0,q),[(R*1.0,L_*a),(R*1.13,L_*a),(R*1.13,L_*b),(R*1.0,L_*b)],'y',(x,y,z),GB,8,caps=False)
def rivets(p,X_,pts,r=.0042,m=None):
    for i,(y,z) in enumerate(pts):
        for s in(-1,1): lathe('%s_Rivet_%d_%d'%(p,i,s+1),[(r,0),(r*.8,r*.35),(0,r*.5)],'x',(tx+s*X_,y,z),m or GB,8,rot=(0,0,math.pi if s<0 else 0))
def ribbed(name,c,r,l,n,m,axis='y'):
    q=[(0,-l/2),(r*.8,-l/2)]
    for i in range(n): a=-l/2+l*(i+.12)/n; b=-l/2+l*(i+.62)/n; q+=[(r,a),(r,b),(r*.80,b+l*.10/n),(r*.80,a+l*.88/n)]
    return lathe(name,q+[(r*.8,l/2),(0,l/2)],axis,c,m,14)
def aim(d): return Vector((0,0,1)).rotation_difference(Vector(d).normalized()).to_euler()
def screw(n,p,d,r=.0065,m=GS):
    """socket head screw with a washer, 6 sided"""
    lathe(n,[(r*1.5,0),(r*1.5,r*.25),(r,r*.25),(r,r*1.05),(r*.5,r*1.05),(0,r*.55)],'z',p,m,7,rot=aim(d))
def plug(n,p,d,r=.014,l=.040,m=DARK):
    """round military connector with knurled ring"""
    lathe(n,[(r*1.35,0),(r*1.35,.004),(r*.9,.004),(r*.9,l*.22),(r*1.12,l*.24),(r*1.12,l*.60),(r*.9,l*.62),(r*.8,l*.9),(r*.45,l),(0,l)],'z',p,m,12,rot=aim(d))
Z0=GZ+.005; y1=y0                                        # bore of the machine guns
RT_=lambda a,ax: Matrix.Rotation(math.radians(a),4,ax)
FEED={'MG3':.07,'MG5':.07,'M2':.115,'GMW':.12}            # middle of a round in the feed, ahead of the weapon mount
BORE={'MG3':.085,'MG5':.085,'M2':.085,'GMW':.08}          # over the mount
FEEDZ={'MG3':.0275,'MG5':.018,'M2':.032,'GMW':.003}       # belt over the bore
RADIUS={'MG3':.0061,'MG5':.0061,'M2':.0102,'GMW':.0215}; PITCH={'MG3':.0145,'MG5':.0145,'M2':.0245,'GMW':.0455}; ROUNDS={'MG3':30,'MG5':30,'M2':18,'GMW':10}
FIRST={'MG3':.030,'MG5':.030,'M2':.022,'GMW':.020}        # first round, from the start of the path
HINGE={'MG3':dict(cover=(0,-.022+.076,.047),handle=(.05,-.104,-.015),bolt=(.014,-.014,.025),barrel=(0,.276,0)),'MG5':dict(cover=(0,.070,.029),handle=(.05,-.05,0),bolt=(0,0,0),barrel=(0,.3,0)),
       'M2':dict(handle=(.05,-.2,.02),barrel=(0,.4,0)),'GMW':dict(cover=(0,.083,.045),barrel=(0,.3,0))}      # seen from the bore above the feed
CUT_COVER=((-.070,.0835),.0415)                           # GMW: the raised plate over the feed, y from/to and lower edge
def smooth_path(q,n=5):
    """points of a curve through all the given ones"""
    q=[Vector((x,0,z)) for x,z in q]; q=[2*q[0]-q[1]]+q+[2*q[-1]-q[-2]]; r=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for k in range(n): t=k/n; p=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); r.append((round(p.x,4),round(p.z,4)))
    return r+[(round(q[-2].x,4),round(q[-2].z,4))]
def belt_path(g,station):
    """x,z of the belt seen from the weapon mount: out of the feed, then down the trough of the FLW 200 or over the roller into the can of the 1530"""
    r=RADIUS[g]; z=BORE[g]+FEEDZ[g]; a=[(.022,z),(-.030,z),(-.062-r*.6,z-.002)]
    if station=='FLW': h=.007+r; C=lambda u:(-.205-.8154*u-.5788*h,.038-.5788*u+.8154*h); return smooth_path(a+[C(.012),C(.07),C(.16),C(.28),C(.40)])
    top=.058+r; return smooth_path(a+[(-.134,top),(-.160-r*.4,top-.012),(-.186,top-.045),(-.194,top-.085),(-.194,-.068+r)])
def along(path,d):
    """place and slope at the distance d from the start of a line"""
    for (x,z),(x1,z1) in zip(path,path[1:]):
        l=math.dist((x,z),(x1,z1))
        if d<=l or (x1,z1)==path[-1]: return x+(x1-x)*d/l,z+(z1-z)*d/l,math.atan2(z-z1,x-x1)
        d-=l
GUNMAT={'MG3':{'Barrel':GS,'Bolt':GS,'':GB},'MG5':{'BodyTan':GT,'CoverTan':GT,'Handle':GP,'':GB},'M2':{'HandleGrip':GP,'Handle':GS,'':GB},'GMW':{'Barrel':GB,'':GB}}
def load_parts(g):
    d={'MG3':'mg3_kingstonlee96','MG5':'mg5_DU1701','M2':'m2_haoliu95','GMW':'gmg_ScurvyWoof'}[g]; old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'third_party',d,g.lower()+'_parts.glb')); got={}
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type=='MESH': me=o.data.copy(); me.transform(o.matrix_world); got.setdefault(o.name.split('.')[0],[]).append(me)
        bpy.data.objects.remove(o)
    return got
def gun_object(name,parts,m):
    """one object of several meshes, smooth with crisp edges"""
    b=bmesh.new()
    for me in parts: b.from_mesh(me)
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for k in [a.name for a in me.attributes if a.name=='custom_normal']: me.attributes.remove(me.attributes[k])
    me.materials.clear()
    for x in (m if isinstance(m,tuple) else (m,)): me.materials.append(x)
    me.polygons.foreach_set('material_index',[0]*len(me.polygons)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35))
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.parent=root; return o
def belt(g,place):
    """the round and the link of the original, once for every place"""
    got=GOT[g]; path=belt_path(g,globals().get('STATION') or ('1530' if g in('MG3','GMW') else 'FLW'))
    if g=='GMW':
        q=[lathe('r_',[(0,0),(.0215,0),(.0215,.005),(.0198,.007),(.0198,.045),(0,.045)],'y',(0,-.0555,0),CB,16),lathe('s_',[(.0198,.045),(.0198,.080),(.0180,.092),(.0120,.106),(.0050,.111),(0,.111)],'y',(0,-.0555,0),CG,16),lathe('l_',[(.0200,.014),(.0222,.014),(.0222,.036),(.0200,.036)],'y',(0,-.0555,0),GB,14,caps=False),box('b_',(.0225,-.0305,0),(.020,.018,.010),GB,0)]
        bpy.context.view_layer.update()
        for o in q: o.data.transform(o.matrix_world)
        R1=[(q[0].data.copy(),CB),(q[1].data.copy(),CG)]; L1=[(q[2].data.copy(),GB),(q[3].data.copy(),GB)]
        for o in q: bpy.data.objects.remove(o)
    else:
        R1=[(got['Round'][0],CB)]+([(got['RoundTip'][0],CC)] if 'RoundTip' in got else []); L1=[(got['Link'][0],GB)]
    for i in range(ROUNDS[g]):
        x,z,a=along(path,FIRST[g]+PITCH[g]*i); M=place@Matrix.Translation((x,FEED[g],z))@RT_(-math.degrees(a),'Y')
        for n,src in (('Round',R1),('Link',L1)):
            for k,(me,m) in enumerate(src):
                me=me.copy(); me.transform(M); o=gun_object('%s_%s_%02d%s'%(g,n,i,'abc'[k]),[me],m if n!='Round' or len(src)>1 else (CB,CC))
                if n=='Round' and len(src)==1:              # bullet of a cartridge that is one piece
                    inv=M.inverted(); y=[(inv@v.co).y for v in o.data.vertices]; cut=max(y)-(max(y)-min(y))*.25
                    for p in o.data.polygons: p.material_index=int((inv@p.center).y>cut)
GOT={}
def third_party_gun(g):
    GOT[g]=got=load_parts(g); place=Matrix.Translation((tx,y0,GZ-.08)); M=place@Matrix.Translation((0,FEED[g],BORE[g])); P=g+'_'
    if g=='GMW':                                             # cut the cover loose, both cuts closed
        (ya,yb),zc=CUT_COVER; body=[]; lid=[]
        for me in got['Body']:
            z=[v.co.z for v in me.vertices]; y=[v.co.y for v in me.vertices]
            if max(z)<zc+.001 or max(y)<ya or min(y)>yb: body.append(me); continue
            if min(z)>zc and min(y)>ya-.002 and max(y)<yb+.002: lid.append(me); continue
            if len(me.polygons)<600: body.append(me); continue
            for keep in (0,1):
                b=bmesh.new(); b.from_mesh(me)
                for co,no in (((0,ya,0),(0,1,0)),((0,yb,0),(0,1,0)),((0,0,zc),(0,0,1))): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no)
                inside=lambda f:(lambda c:ya<c.y<yb and c.z>zc)(f.calc_center_median())
                bmesh.ops.delete(b,geom=[f for f in b.faces if inside(f)!=bool(keep)],context='FACES'); q=bpy.data.meshes.new('c'); b.to_mesh(q); b.free(); (lid if keep else body).append(q)
        got['Body']=body; got['Cover']=lid
    for n,parts in got.items():
        if n in ('Round','RoundTip','Link') or (g=='GMW' and n=='Barrel'): continue
        q=[]
        for me in parts: me=me.copy(); me.transform(M); q.append(me)
        gun_object(P+(n if n!='Body' else 'Receiver'),q,GUNMAT[g].get(n,GUNMAT[g]['']))
    belt(g,place); return P,tx,y0+FEED[g],GZ-.08+BORE[g]
def cradle(P,X_,Y,Z,zt,xs=.0365,m=GB):
    """plate with two rails under the gun, zt = its top seen from the bore"""
    box(P+'Cradle_Plate',(X_,y0+.03,Z+zt-.006),(.076,.34,.012),m,.003)
    for s in(-1,1): prof(P+'Cradle_Rail_%d'%(s+1),*sorted((X_+s*xs,X_+s*(xs+.006))),[(y0-.130,Z+zt-.012),(y0+.200,Z+zt-.012),(y0+.200,Z+zt+.004),(y0+.165,Z+zt+.030),(y0+.130,Z+zt+.030),(y0+.105,Z+zt+.006),(y0-.095,Z+zt+.006),(y0-.130,Z+zt)],m,.0015); cyl(P+'Cradle_Pin_%d'%(s+1),.0075,.012,'x',(X_+s*(xs+.008),y0+.148,Z+zt+.016),GS,12)
    lathe(P+'Cradle_Damper',[(0,0),(.012,0),(.012,.13),(.007,.134),(.007,.19),(0,.19)],'y',(X_,y0+.02,Z+zt-.015),GB,14); lathe(P+'Cradle_Spring',[q for i in range(7) for q in((.0074,.136+.0078*i),(.0106,.1385+.0078*i),(.0106,.1405+.0078*i))]+[(.0074,.19)],'y',(X_,y0+.02,Z+zt-.015),GS,12,caps=False)
# ==== MG3: buffer cap instead of the stock ====
def mg3():
    P,X_,Y,Z=third_party_gun('MG3'); cradle(P,X_,Y,Z,-.062)
    lathe(P+'Buffer',[(0,-.052),(.019,-.052),(.024,-.047),(.024,-.028),(.0275,-.024),(.0275,.004),(0,.004)],'y',(X_,Y-.336,Z),GB,24); box(P+'Buffer_Catch',(X_,Y-.350,Z-.034),(.020,.024,.010),GS,.002)
    box(P+'Solenoid',(X_,Y-.150,Z-.050),(.036,.066,.026),GB,.004); cyl(P+'Solenoid_Plug',.009,.022,'x',(X_-.027,Y-.160,Z-.050),GS,12)
# ==== MG5: stock, grip, bipod and sights removed ====
def mg5():
    P,X_,Y,Z=third_party_gun('MG5'); cradle(P,X_,Y,Z,-.083)
    lathe(P+'Buffer',[(0,-.030),(.014,-.030),(.017,-.026),(.017,.004),(0,.004)],'y',(X_,Y-.296,Z-.010),GP,18)
# ==== M2: solenoid and buffer instead of the spade grips ====
def m2():
    P,X_,Y,Z=third_party_gun('M2'); cradle(P,X_,Y,Z,-.094,.0425)
    prof(P+'Back_Plate',X_-.043,X_+.043,[(Y-.508,Z-.066),(Y-.492,Z-.066),(Y-.492,Z+.066),(Y-.508,Z+.066)],GB,.003); lathe(P+'Buffer',[(.0,-.050),(.017,-.050),(.021,-.046),(.021,-.012),(.026,-.010),(.026,0),(0,0)],'y',(X_,Y-.507,Z+.012),GB,20)
    box(P+'Solenoid',(X_,Y-.526,Z-.040),(.050,.040,.046),GB,.006); cyl(P+'Solenoid_Plug',.010,.024,'x',(X_-.035,Y-.526,Z-.040),GS,12)
    for i,(x,z) in enumerate(((-.034,.055),(.034,.055),(-.034,-.056),(.034,-.056))): lathe(P+'Back_Screw_%d'%i,[(0,-.004),(.0055,-.004),(.0055,0)],'y',(X_+x,Y-.507,Z+z),GS,8)
# ==== GMW, 40 mm: grips removed; screws, solenoid and link chute added ====
def gmw():
    P,X_,Y,Z=third_party_gun('GMW')
    # round barrel with the sleeve at the muzzle: the original's has eight sides
    lathe(P+'Barrel_Nut',[(0,.092),(.0330,.092),(.0330,.106),(.0290,.118),(.0250,.122),(0,.122)],'y',(X_,Y,Z),GB,28); lathe(P+'Barrel',[(0,.100),(.0225,.100),(.0215,.400),(0,.400)],'y',(X_,Y,Z),GS,28)
    lathe(P+'Barrel_Sleeve',[(.0215,.384),(.0285,.388),(.0285,.402),(.0300,.404),(.0300,.412),(.0285,.414),(.0285,.520)],'y',(X_,Y,Z),GB,28,caps=False)
    r=.0285; nu=6; du=2*math.pi*r/nu; outward(perf(P+'Barrel_Holes',lambda u,v,d:(X_+(r-d)*math.sin(u/r),Y+.520+v,Z+(r-d)*math.cos(u/r)),nu,1,du,.050,(.0036,.0140),GB,.0040),lambda c:Vector((X_,c.y,Z)))
    lathe(P+'Barrel_Ring',[(.0285,.570),(.0285,.582),(.0275,.585),(.0215,.585),(.0202,.578),(.0202,.440),(0,.440)],'y',(X_,Y,Z),GB,28)
    for i,y in enumerate((-.36,-.29,-.22,-.15,-.08,.0,.06)):
        for s in(-1,1): lathe(P+'Rivet_%d_%d'%(i,s+1),[(.0046,-.002),(.0046,0),(.0036,.0018),(0,.0024)],'x',(X_+s*.0745,Y+y,Z-.052),GB,10,rot=(0,0,math.pi if s<0 else 0))
    box(P+'Solenoid',(X_,Y-.462,Z-.036),(.056,.040,.040),GB,.005); cyl(P+'Solenoid_Plug',.010,.024,'x',(X_-.038,Y-.462,Z-.036),GS,12)
import bmesh
for _g in GUNSET: {'M2':m2,'MG3':mg3,'MG5':mg5,'GMW':gmw}[_g]()        # the caller says which ones
