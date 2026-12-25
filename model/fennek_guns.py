"""The guns: M2, MG3, MG5 and GMW with real perforations, rivets and belts. Executed by build_fennek_functional.py and preview_guns.py.
Needs the helpers of build_fennek_detail.py and tx (centre line), GZ (bore of the GMW), y0 (weapon mount). Bore axis = +Y, belts come in from the left (-X).
Shapes from photos on Wikimedia Commons and the known overall lengths; small parts are estimates."""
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
Z0=GZ+.005; y1=y0+.06                                    # the M2 sits 6 cm further forward so the gunner's lid clears it

# ==== M2HB, 12.7 mm: 1.65 m, barrel 1.14 m ====
def m2():
    P='M2_'; Y=y1; Z=Z0; n=lambda s:P+s
    for s in(-1,1): prof(n('Side_%d'%(s+1)),*sorted((tx+s*.0335,tx+s*.0395)),[(Y-.285,Z-.084),(Y+.155,Z-.084),(Y+.155,Z+.036),(Y-.285,Z+.036)],GB,.0012)
    box(n('Receiver'),(tx,Y-.065,Z-.026),(.068,.438,.110),GB,.001); box(n('Bottom'),(tx,Y-.065,Z-.0865),(.074,.440,.008),GB,.0015)
    sect(n('Top_Plate'),Y-.285,Y-.118,[(tx-.039,Z+.036),(tx+.039,Z+.036),(tx+.039,Z+.043),(tx-.039,Z+.043)],GB)
    # cover: flat sides, raised middle, front hinge, latch on the rear right
    sect(n('Cover'),Y-.114,Y+.140,[(tx-.041,Z+.036),(tx+.041,Z+.036),(tx+.041,Z+.054),(tx+.024,Z+.063),(tx-.024,Z+.063),(tx-.041,Z+.054)],GB,.002)
    sect(n('Cover_Rib'),Y-.095,Y+.085,[(tx-.012,Z+.062),(tx+.012,Z+.062),(tx+.009,Z+.069),(tx-.009,Z+.069)],GB,.0015); box(n('Cover_Plate'),(tx,Y+.112,Z+.0645),(.040,.030,.004),GB,.001)
    cyl(n('Cover_Pin'),.0075,.092,'x',(tx,Y+.147,Z+.046),GB,14); cyl(n('Cover_Pin_End'),.0045,.102,'x',(tx,Y+.147,Z+.046),GS,10)
    tube(n('Cover_Latch'),fillet([(tx+.030,Y-.104,Z+.056),(tx+.052,Y-.104,Z+.052),(tx+.052,Y-.070,Z+.050)],.008),.0040,GS,8)
    # rear sight: base, leaf folded up between two ears, windage knob
    box(n('Sight_Base'),(tx,Y-.178,Z+.0465),(.046,.074,.008),GB,.0015)
    for s in(-1,1): prof(n('Sight_Ear_%d'%(s+1)),*sorted((tx+s*.0195,tx+s*.0235)),[(Y-.212,Z+.050),(Y-.150,Z+.050),(Y-.160,Z+.070),(Y-.186,Z+.074),(Y-.205,Z+.066)],GB,.001)
    box(n('Sight_Leaf'),(tx,Y-.178,Z+.063),(.032,.052,.005),GB,.001); box(n('Sight_Slide'),(tx,Y-.186,Z+.067),(.036,.012,.009),GS,.001); ribbed(n('Sight_Knob'),(tx+.034,Y-.170,Z+.056),.0085,.012,4,GB,'x')
    # front: trunnion block, front sight in its ring
    box(n('Trunnion'),(tx,Y+.166,Z-.018),(.074,.026,.104),GB,.003); lathe(n('Trunnion_Ring'),[(.034,0),(.0415,.001),(.0415,.017),(.037,.021)],'y',(tx,Y+.176,Z),GB,28,caps=False)
    prof(n('Front_Sight'),tx-.0022,tx+.0022,[(Y+.150,Z+.050),(Y+.172,Z+.050),(Y+.166,Z+.078),(Y+.156,Z+.078)],GB,.0006); lathe(n('Front_Sight_Ring'),[(.0135,0),(.0155,0),(.0155,.018),(.0135,.018)],'y',(tx,Y+.152,Z+.073),GB,18,caps=False); box(n('Front_Sight_Base'),(tx,Y+.162,Z+.047),(.024,.030,.012),GB,.0015)
    rivets(P+'A',.0395,[(Y-.268+.046*i,Z-.074) for i in range(10)]+[(Y-.268+.052*i,Z+.026) for i in range(4)]+[(Y+.142,Z-.05),(Y+.142,Z-.022),(Y+.142,Z+.006),(Y+.112,Z-.05),(Y-.25,Z-.045),(Y-.25,Z-.015)])
    # right: slide with charging handle, bolt slot, ejection; left: feedway
    box(n('Slot'),(tx+.0398,Y-.080,Z+.002),(.0018,.230,.013),GP,0); prof(n('Slide'),tx+.040,tx+.047,[(Y-.205,Z-.018),(Y+.060,Z-.018),(Y+.072,Z-.006),(Y+.060,Z-.004),(Y-.205,Z-.004)],GB,.0012); box(n('Slide_Block'),(tx+.050,Y+.040,Z-.004),(.016,.040,.026),GB,.003)
    tube(n('Charger_Stem'),[(tx+.050,Y+.046,Z-.004),(tx+.076,Y+.046,Z-.004)],.0050,GS,10); ribbed(n('Charger_Grip'),(tx+.096,Y+.046,Z-.004),.0115,.046,5,GB,'x')
    box(n('Feed_Mouth'),(tx-.0400,Y+.045,Z+.018),(.003,.150,.026),GP,0); prof(n('Feed_Tray'),tx-.066,tx-.039,[(Y-.030,Z+.000),(Y+.122,Z+.000),(Y+.122,Z+.005),(Y-.030,Z+.005)],GB,.001)
    for s in(-1,1): prof(n('Feed_Side_%d'%(s+1)),tx-.066,tx-.039,[(Y+.046+s*.076-.002,Z+.0),(Y+.046+s*.076+.002,Z+.0),(Y+.046+s*.076+.002,Z+.034),(Y+.046+s*.076-.002,Z+.034)],GB,.0008)
    box(n('Feed_Pawl'),(tx-.043,Y+.045,Z+.042),(.012,.052,.010),GS,.002)
    # link chute on the right, empties fall out below
    prof(n('Link_Chute'),tx+.0395,tx+.064,[(Y-.010,Z+.004),(Y+.030,Z+.004),(Y+.030,Z+.036),(Y-.010,Z+.036)],GB,.002); box(n('Link_Mouth'),(tx+.0642,Y+.010,Z+.020),(.001,.032,.024),GP,0)
    # back plate with buffer tube, firing solenoid and its cable
    prof(n('Back_Plate'),tx-.043,tx+.043,[(Y-.302,Z-.092),(Y-.285,Z-.092),(Y-.285,Z+.044),(Y-.302,Z+.044)],GB,.003); lathe(n('Buffer'),[(.0,-.056),(.017,-.056),(.021,-.052),(.021,-.012),(.026,-.010),(.026,0),(0,0)],'y',(tx,Y-.302,Z-.004),GB,20); box(n('Back_Latch'),(tx,Y-.309,Z+.032),(.026,.014,.018),GS,.003)
    box(n('Solenoid'),(tx,Y-.332,Z-.058),(.050,.062,.052),GB,.006); cyl(n('Solenoid_Plug'),.011,.026,'x',(tx-.036,Y-.336,Z-.058),GS,12)
    for i,(x,z) in enumerate(((-.034,.034),(.034,.034),(-.034,-.082),(.034,-.082))): lathe(n('Back_Screw_%d'%i),[(0,-.004),(.0055,-.004),(.0055,0)],'y',(tx+x,Y-.302,Z+z),GS,8)
    tube(n('Cable'),fillet([(tx-.048,Y-.336,Z-.058),(tx-.066,Y-.330,Z-.060),(tx-.062,Y-.250,Z-.080),(tx-.052,Y-.140,Z-.094)],.018),.0042,GP,7)
    # barrel support: 4 staggered rows of round holes
    r=.0365; nu=8; du=2*math.pi*r/nu; Ls=.228; nv=5
    o=perf(n('Jacket'),lambda u,v,d:(tx+(r-d)*math.sin(u/r),Y+.196+v,Z+(r-d)*math.cos(u/r)),nu,nv,du,Ls/nv,(.0098,.0125),GB,.0042,True); outward(o,lambda c:Vector((tx,c.y,Z)))
    lathe(n('Jacket_Ring'),[(.024,.002),(.0385,.002),(.0385,.016),(.034,.021),(.024,.021)],'y',(tx,Y+.418,Z),GB,28,caps=False); lathe(n('Jacket_Liner'),[(.0325,.0),(.0325,.20)],'y',(tx,Y+.20,Z),GP,20,caps=False).data.flip_normals()
    # heavy barrel with carrier
    lathe(n('Barrel'),[(0,0),(.0230,0),(.0230,.262),(.0245,.264),(.0245,.300),(.0225,.304),(.0215,.42),(.0190,.80),(.0185,.96),(.0215,.966),(.0215,1.030),(.0195,1.034),(.0100,1.034),(.0066,1.026),(.0066,.95),(0,.95)],'y',(tx,Y+.176,Z),GB,26)
    lathe(n('Carrier'),[(.0232,0),(.0305,0),(.0305,.036),(.0232,.036)],'y',(tx,Y+.474,Z),GB,24,caps=False); box(n('Carrier_Lug'),(tx-.010,Y+.492,Z+.038),(.020,.026,.024),GB,.003)
    tube(n('Carrier_Arm'),fillet([(tx-.010,Y+.492,Z+.040),(tx-.020,Y+.492,Z+.078),(tx-.020,Y+.520,Z+.086)],.012),.0062,GB,9); ribbed(n('Carrier_Grip'),(tx-.020,Y+.565,Z+.086),.0140,.100,9,GP)
    # cradle: slide rails with recoil dampers
    box(n('Cradle'),(tx,Y+.02,Z-.099),(.084,.40,.014),GREEN,.003)
    for s in(-1,1):
        prof(n('Cradle_Rail_%d'%(s+1)),*sorted((tx+s*.0425,tx+s*.0495)),[(Y-.150,Z-.105),(Y+.215,Z-.105),(Y+.215,Z-.080),(Y+.175,Z-.066),(Y+.130,Z-.066),(Y+.110,Z-.082),(Y-.110,Z-.082),(Y-.150,Z-.090)],GREEN,.0015); cyl(n('Cradle_Pin_%d'%(s+1)),.0085,.012,'x',(tx+s*.052,Y+.152,Z-.080),GS,12)
        lathe(n('Damper_%d'%(s+1)),[(0,0),(.0125,0),(.0125,.120),(.0075,.124),(.0075,.186),(0,.186)],'y',(tx+s*.026,Y+.055,Z-.112),GB,14); lathe(n('Damper_Spring_%d'%(s+1)),[q for i in range(8) for q in((.0078,.126+.0075*i),(.0112,.1285+.0075*i),(.0112,.1305+.0075*i))]+[(.0078,.186)],'y',(tx+s*.026,Y+.055,Z-.112),GS,12,caps=False)
    round_belt('M2',[(tx-.054-.0235*i,Z+.0165-.0022*i*i*.62) for i in range(6)],(Y-.026,.099,.0100,.138))

# ==== MG3, 7.62 mm: barrel 565 mm, rectangular jacket ====
def mg3():
    P='MG3_'; Y=y0; Z=Z0; n=lambda s:P+s
    sect(n('Receiver'),Y-.235,Y+.150,[(tx-.027,Z-.052),(tx+.027,Z-.052),(tx+.031,Z-.046),(tx+.031,Z-.018),(tx+.027,Z-.012),(tx+.027,Z+.006),(tx+.031,Z+.012),(tx+.031,Z+.026),(tx-.031,Z+.026),(tx-.031,Z+.012),(tx-.027,Z+.006),(tx-.027,Z-.012),(tx-.031,Z-.018),(tx-.031,Z-.046)],GB,.0018)
    # cover: narrow at the latch, wide over the feed
    prof(n('Cover'),tx-.024,tx+.024,[(Y-.205,Z+.026),(Y+.146,Z+.026),(Y+.146,Z+.048),(Y+.120,Z+.057),(Y-.050,Z+.061),(Y-.190,Z+.052),(Y-.205,Z+.044)],GB,.004); prof(n('Cover_Feed'),tx-.041,tx+.036,[(Y-.005,Z+.024),(Y+.142,Z+.024),(Y+.142,Z+.043),(Y+.120,Z+.051),(Y+.020,Z+.051),(Y-.005,Z+.043)],GB,.003)
    prof(n('Cover_Rib'),tx-.006,tx+.006,[(Y-.180,Z+.050),(Y+.110,Z+.056),(Y+.100,Z+.064),(Y-.050,Z+.067),(Y-.170,Z+.058)],GB,.0015); box(n('Cover_Latch'),(tx,Y-.206,Z+.036),(.052,.016,.020),GB,.003); cyl(n('Cover_Hinge'),.0075,.074,'x',(tx,Y+.152,Z+.036),GB,14); cyl(n('Cover_Hinge_End'),.0045,.082,'x',(tx,Y+.152,Z+.036),GS,10)
    # buffer housing instead of the stock, trigger unit below
    lathe(n('Buffer'),[(0,-.075),(.019,-.075),(.024,-.070),(.024,-.048),(.0275,-.044),(.0275,0),(0,0)],'y',(tx,Y-.235,Z-.012),GB,22); box(n('Buffer_Catch'),(tx,Y-.258,Z-.044),(.020,.030,.010),GS,.002)
    prof(n('Trigger_Box'),tx-.016,tx+.016,[(Y-.205,Z-.052),(Y-.070,Z-.052),(Y-.078,Z-.074),(Y-.150,Z-.080),(Y-.205,Z-.068)],GB,.003)
    # feed on the left, ejection below, charging slide on the right
    prof(n('Feed_Tray'),tx-.074,tx-.029,[(Y+.010,Z+.006),(Y+.125,Z+.006),(Y+.125,Z+.011),(Y+.010,Z+.011)],GB,.001); box(n('Feed_Mouth'),(tx-.0316,Y+.068,Z+.018),(.0015,.110,.014),GP,0)
    for s in(-1,1): box(n('Feed_Side_%d'%(s+1)),(tx-.052,Y+.0675+s*.058,Z+.016),(.044,.003,.020),GB,.0008)
    box(n('Slide_Slot'),(tx+.0274,Y-.045,Z-.003),(.0012,.230,.011),GP,0); prof(n('Slide'),tx+.028,tx+.036,[(Y+.020,Z-.012),(Y+.110,Z-.012),(Y+.110,Z+.006),(Y+.020,Z+.006)],GB,.0015); tube(n('Charger'),fillet([(tx+.034,Y+.034,Z-.003),(tx+.066,Y+.034,Z-.003),(tx+.082,Y+.046,Z-.003)],.010),.0062,GB,10); lathe(n('Charger_Knob'),[(0,-.014),(.0085,-.012),(.0100,0),(.0085,.012),(0,.014)],'y',(tx+.083,Y+.052,Z-.003),GP,12)
    rivets(P+'A',.0312,[(Y-.215+.052*i,Z-.033) for i in range(7)]+[(Y-.215,Z+.019),(Y-.12,Z+.019)],.0034)
    # jacket: folded sheet, long holes on the left and on top, open on the right for the barrel change
    ya,L_=Y+.152,.496; w,h=.0250,.0270; c_=.0065; nv=8; dv=L_/nv
    def side(sx_): return lambda u,v,d:(tx+sx_*(w-d),ya+v,Z-(h-c_)+u)
    def topb(sz_): return lambda u,v,d:(tx-(w-c_)+u,ya+v,Z+sz_*(h-d))
    A=lambda c:Vector((tx,c.y,Z)); fu=2*(h-c_); ft=2*(w-c_)
    outward(perf(n('Jacket_L'),side(-1),1,nv,fu,dv,(.0085,.0225),GB,.0025),A); outward(perf(n('Jacket_T'),topb(1),1,nv,ft,dv,(.0075,.0225),GB,.0025,skip=((0,7),)),A); outward(perf(n('Jacket_B'),topb(-1),1,nv,ft,dv,(.0070,.0200),GB,.0025,skip=((0,0),(0,6))),A)
    outward(perf(n('Jacket_R'),side(1),1,nv,fu,dv,(.0125,dv*.499),GB,.0025,skip=((0,0),(0,7))),A)
    v=[];f=[]
    for sx_,sz_ in((1,1),(-1,1),(-1,-1),(1,-1)):                     # rounded edges
        k=len(v); q=[(tx+sx_*(w-c_+c_*math.cos(a)),Z+sz_*(h-c_+c_*math.sin(a))) for a in(i*math.pi/8 for i in range(5))]; v+=[(x,y,z) for y in(ya,ya+L_) for x,z in q]; f+=[(k+i,k+i+1,k+i+6,k+i+5) for i in range(4)]
    outward(mesh(n('Jacket_Edge'),v,f,GB),A)
    sect(n('Jacket_Front'),ya+L_-.004,ya+L_+.016,[(tx+x,Z+z) for x,z in rbox(.054,.058,.010)],GB,.0015); sect(n('Jacket_Rear'),ya-.004,ya+.014,[(tx+x,Z+z) for x,z in rbox(.056,.060,.009)],GB,.0015)
    box(n('Bipod_Lug'),(tx,ya+L_-.045,Z-.032),(.030,.034,.014),GB,.002); cyl(n('Bipod_Pin'),.0055,.040,'x',(tx,ya+L_-.045,Z-.034),GS,10)
    prof(n('Front_Sight'),tx-.0022,tx+.0022,[(Y+.618,Z+.028),(Y+.655,Z+.028),(Y+.645,Z+.058),(Y+.632,Z+.058)],GB,.0006)
    for s in(-1,1): prof(n('Front_Sight_Ear_%d'%(s+1)),*sorted((tx+s*.0070,tx+s*.0095)),[(Y+.612,Z+.026),(Y+.658,Z+.026),(Y+.648,Z+.062),(Y+.626,Z+.062)],GB,.0008)
    box(n('Rear_Sight_Base'),(tx,Y+.180,Z+.032),(.030,.050,.010),GB,.0015); prof(n('Rear_Sight'),tx-.010,tx+.010,[(Y+.160,Z+.036),(Y+.205,Z+.036),(Y+.166,Z+.062),(Y+.160,Z+.062)],GB,.001); box(n('Rear_Sight_Slide'),(tx,Y+.182,Z+.049),(.028,.010,.008),GS,.001)
    # barrel and recoil booster with its slots
    lathe(n('Barrel'),[(0,0),(.0150,0),(.0150,.10),(.0125,.16),(.0115,.50),(0,.50)],'y',(tx,ya+.01,Z),GS,18)
    lathe(n('Booster'),[(.0,-.004),(.0215,-.004),(.0215,.020),(.0180,.026),(.0180,.034),(.0225,.060),(.0265,.116),(.0265,.124),(.0225,.124),(.0100,.082),(.0045,.082),(.0045,.06),(0,.06)],'y',(tx,ya+L_+.014,Z),GB,24)
    for i in range(6): a=math.pi*i/3+.52; box(n('Booster_Slot_%d'%i),(tx+.0205*math.cos(a),ya+L_+.056,Z+.0205*math.sin(a)),(.0035,.022,.0065),GP,.001,rot=(0,-a,0))
    # cradle with spring buffer
    box(n('Cradle'),(tx,Y+.03,Z-.068),(.076,.34,.012),GREEN,.003)
    for s in(-1,1): prof(n('Cradle_Rail_%d'%(s+1)),*sorted((tx+s*.0365,tx+s*.0425)),[(Y-.130,Z-.074),(Y+.200,Z-.074),(Y+.200,Z-.058),(Y+.165,Z-.040),(Y+.130,Z-.040),(Y+.105,Z-.056),(Y-.095,Z-.056),(Y-.130,Z-.062)],GREEN,.0015); cyl(n('Cradle_Pin_%d'%(s+1)),.0075,.012,'x',(tx+s*.044,Y+.148,Z-.052),GS,12)
    lathe(n('Damper'),[(0,0),(.012,0),(.012,.13),(.007,.134),(.007,.19),(0,.19)],'y',(tx,Y+.02,Z-.083),GB,14); lathe(n('Damper_Spring'),[q for i in range(7) for q in((.0074,.136+.0078*i),(.0106,.1385+.0078*i),(.0106,.1405+.0078*i))]+[(.0074,.19)],'y',(tx,Y+.02,Z-.083),GS,12,caps=False)
    round_belt('MG3',[(tx-.040-.0142*i,Z+.0195-.0013*i*i*.55) for i in range(11)],(Y+.026,.051,.0060,.071))

# ==== MG5 (HK121), 7.62 mm, sand coloured, stock removed ====
def mg5():
    P='MG5_'; Y=y0; Z=Z0; n=lambda s:P+s
    sect(n('Receiver'),Y-.215,Y+.165,[(tx-.026,Z-.048),(tx+.026,Z-.048),(tx+.031,Z-.040),(tx+.031,Z-.010),(tx+.034,Z-.006),(tx+.034,Z+.012),(tx+.031,Z+.016),(tx+.031,Z+.028),(tx-.031,Z+.028),(tx-.031,Z+.016),(tx-.034,Z+.012),(tx-.034,Z-.006),(tx-.031,Z-.010),(tx-.031,Z-.040)],GT,.0018)
    prof(n('Cover'),tx-.029,tx+.029,[(Y-.200,Z+.028),(Y+.130,Z+.028),(Y+.130,Z+.046),(Y+.112,Z+.057),(Y-.160,Z+.057),(Y-.200,Z+.046)],GT,.003); cyl(n('Cover_Hinge'),.013,.072,'x',(tx,Y+.146,Z+.034),GP,18); cyl(n('Cover_Hinge_End'),.006,.078,'x',(tx,Y+.146,Z+.034),GS,10); box(n('Cover_Latch'),(tx,Y-.203,Z+.036),(.050,.014,.018),GP,.003)
    box(n('Rail'),(tx,Y-.025,Z+.0600),(.0156,.264,.007),GP,.0008)
    for i in range(26): box(n('Rail_Tooth_%d'%i),(tx,Y-.151+.0100*i,Z+.0652),(.0212,.0052,.0050),GP,.0006)
    prof(n('End_Plate'),tx-.030,tx+.030,[(Y-.236,Z-.046),(Y-.213,Z-.050),(Y-.213,Z+.030),(Y-.228,Z+.030),(Y-.236,Z+.022)],GT,.003); lathe(n('End_Buffer'),[(0,-.034),(.014,-.034),(.017,-.030),(.017,0),(0,0)],'y',(tx,Y-.235,Z-.010),GP,18)
    prof(n('Trigger_Box'),tx-.017,tx+.017,[(Y-.200,Z-.048),(Y-.075,Z-.048),(Y-.082,Z-.066),(Y-.140,Z-.072),(Y-.200,Z-.064)],GT,.003)
    # raised ribs pressed into the receiver, screws, selector
    for s in(-1,1):
        prof(n('Rib_%d'%(s+1)),*sorted((tx+s*.0305,tx+s*.0325)),[(Y-.195,Z-.030),(Y-.030,Z-.024),(Y-.030,Z-.018),(Y-.195,Z-.018)],GT,.0008); cyl(n('Pin_A_%d'%(s+1)),.0060,.004,'x',(tx+s*.0325,Y-.198,Z-.040),GP,12); cyl(n('Pin_B_%d'%(s+1)),.0072,.005,'x',(tx+s*.0325,Y+.128,Z-.032),GP,14)
    rivets(P+'A',.0315,[(Y-.18+.05*i,Z-.038) for i in range(5)]+[(Y+.100,Z-.036)],.0030,GP)
    box(n('Feed'),(tx-.050,Y+.066,Z+.004),(.040,.108,.005),GP,.001); box(n('Feed_Mouth'),(tx-.0345,Y+.066,Z+.019),(.0012,.104,.016),GP,0)
    for s in(-1,1): box(n('Feed_Side_%d'%(s+1)),(tx-.050,Y+.066+s*.054,Z+.014),(.040,.003,.022),GP,.0008)
    box(n('Slide_Slot'),(tx+.0344,Y-.050,Z+.003),(.0010,.215,.009),GP,0); box(n('Eject'),(tx+.0315,Y+.070,Z-.024),(.003,.070,.022),GP,.0008); tube(n('Charger'),[(tx+.034,Y+.020,Z+.003),(tx+.066,Y+.020,Z+.003)],.0055,GP,10); ribbed(n('Charger_Grip'),(tx+.071,Y+.020,Z+.003),.0082,.036,4,GP,'z')
    # hand guard: folded sheet with round holes, open below where the gas tube runs
    ya,L_=Y+.165,.265; w=.0235; hz,lz=.0285,-.014; c_=.007; nv=11; dv=L_/nv; A=lambda c:Vector((tx,c.y,Z))
    for s in(-1,1): outward(perf(n('Guard_%d'%(s+1)),(lambda s:lambda u,v,d:(tx+s*(w-d),ya+v,Z+lz+u))(s),1,nv,hz-c_-lz,dv,(.0066,.0066),GT,.0025),A)
    outward(perf(n('Guard_T'),lambda u,v,d:(tx-(w-c_)+u,ya+v,Z+hz-d),1,nv,2*(w-c_),dv,(.0066,.0066),GT,.0025,skip=((0,0),(0,9),(0,10))),A)
    v=[];f=[]
    for s in(1,-1): k=len(v); q=[(tx+s*(w-c_+c_*math.cos(a)),Z+hz-c_+c_*math.sin(a)) for a in(i*math.pi/8 for i in range(5))]; v+=[(x,y,z) for y in(ya,ya+L_) for x,z in q]; f+=[(k+i,k+i+1,k+i+6,k+i+5) for i in range(4)]
    outward(mesh(n('Guard_Edge'),v,f,GT),A)
    for i,y in enumerate((ya+.004,ya+L_-.004)): sect(n('Guard_End_%d'%i),y-.006,y+.006,[(tx-.0245,Z-.030),(tx+.0245,Z-.030),(tx+.0245,Z+.022),(tx+.0165,Z+.030),(tx-.0165,Z+.030),(tx-.0245,Z+.022)],GT,.0015)
    cyl(n('Gas_Tube'),.0135,.285,'y',(tx,ya+.128,Z-.036),GT,16); lathe(n('Gas_Plug'),[(0,0),(.0125,0),(.0125,.022),(.0095,.026),(.0095,.040),(0,.040)],'y',(tx,ya+.268,Z-.036),GP,14)
    for s in(-1,1):
        box(n('Side_Rail_%d'%(s+1)),(tx+s*.0225,ya+.155,Z-.036),(.010,.092,.013),GP,.001)
        for i in range(9): box(n('Side_Tooth_%d_%d'%(s+1,i)),(tx+s*.0290,ya+.115+.010*i,Z-.036),(.0045,.0052,.020),GP,.0005)
    lathe(n('Barrel'),[(0,0),(.0165,0),(.0165,.285),(.0130,.300),(.0118,.400),(.0118,.412),(0,.412)],'y',(tx,ya+.01,Z),GB,20)
    r=.0145; nu=5; du=2*math.pi*r/nu; outward(perf(n('Hider'),lambda u,v,d:(tx+(r-d)*math.sin(u/r),Y+.700+v,Z+(r-d)*math.cos(u/r)),nu,1,du,.040,(.0036,.0165),GB,.0040),lambda c:Vector((tx,c.y,Z))); lathe(n('Hider_Rear'),[(.0118,0),(.0148,.001),(.0148,.112),(.0118,.112)],'y',(tx,Y+.588,Z),GB,20,caps=False); lathe(n('Hider_Front'),[(.0145,0),(.0145,.006),(.0100,.006),(.0100,-.04)],'y',(tx,Y+.740,Z),GB,20,caps=False)
    box(n('Sight_Base'),(tx,ya+L_-.026,Z+.032),(.022,.036,.008),GP,.001); prof(n('Front_Sight'),tx-.009,tx+.009,[(ya+L_-.040,Z+.034),(ya+L_-.012,Z+.034),(ya+L_-.016,Z+.044),(ya+L_-.036,Z+.044)],GP,.0015); box(n('Rear_Sight'),(tx,Y+.120,Z+.063),(.024,.024,.012),GP,.002)
    tube(n('Carry_Arm'),fillet([(tx+.014,Y+.170,Z+.034),(tx+.040,Y+.170,Z+.048),(tx+.046,Y+.190,Z+.050)],.010),.0060,GP,9); ribbed(n('Carry_Grip'),(tx+.046,Y+.245,Z+.050),.0135,.108,6,GT)
    box(n('Cradle'),(tx,Y+.03,Z-.068),(.076,.34,.012),GREEN,.003)
    for s in(-1,1): prof(n('Cradle_Rail_%d'%(s+1)),*sorted((tx+s*.0365,tx+s*.0425)),[(Y-.130,Z-.074),(Y+.200,Z-.074),(Y+.200,Z-.058),(Y+.165,Z-.036),(Y+.130,Z-.036),(Y+.105,Z-.056),(Y-.095,Z-.056),(Y-.130,Z-.062)],GREEN,.0015); cyl(n('Cradle_Pin_%d'%(s+1)),.0075,.012,'x',(tx+s*.044,Y+.148,Z-.048),GS,12)
    lathe(n('Damper'),[(0,0),(.013,0),(.013,.16),(.008,.164),(.008,.22),(0,.22)],'y',(tx,Y+.02,Z-.084),GS,16)
    round_belt('MG5',[(tx-.042-.0142*i,Z+.0135-.0013*i*i*.55) for i in range(11)],(Y+.026,.051,.0060,.071))

# ==== GMW (40 mm grenade machine gun) ====
def gmw():
    P='GMW_'; Y=ty; Z=GZ; n=lambda s:P+s
    sect(n('Receiver'),Y+.000,Y+.470,[(tx-.050,Z-.062),(tx+.050,Z-.062),(tx+.056,Z-.054),(tx+.056,Z-.020),(tx+.052,Z-.015),(tx+.052,Z+.014),(tx+.056,Z+.019),(tx+.056,Z+.042),(tx-.056,Z+.042),(tx-.056,Z+.019),(tx-.052,Z+.014),(tx-.052,Z-.015),(tx-.056,Z-.020),(tx-.056,Z-.054)],GB,.002)
    prof(n('Feed_Cover'),tx-.070,tx+.070,[(Y+.085,Z+.042),(Y+.345,Z+.042),(Y+.345,Z+.066),(Y+.318,Z+.088),(Y+.120,Z+.088),(Y+.085,Z+.070)],GB,.004); prof(n('Feed_Cover_Panel'),tx-.050,tx+.050,[(Y+.130,Z+.087),(Y+.310,Z+.087),(Y+.304,Z+.091),(Y+.136,Z+.091)],GB,.0012)
    for i in range(4): box(n('Cover_Groove_%d'%i),(tx,Y+.155+.042*i,Z+.0914),(.080,.010,.002),GP,0)
    cyl(n('Cover_Hinge'),.0095,.150,'x',(tx,Y+.352,Z+.054),GB,14); cyl(n('Cover_Hinge_End'),.0055,.160,'x',(tx,Y+.352,Z+.054),GS,10); box(n('Cover_Latch'),(tx,Y+.080,Z+.056),(.060,.014,.022),GS,.003)
    box(n('Top_Plate'),(tx,Y+.040,Z+.045),(.096,.076,.008),GB,.0015); box(n('Sight_Rail'),(tx+.030,Y+.042,Z+.053),(.0156,.070,.008),GB,.0008)
    for i in range(7): box(n('Sight_Tooth_%d'%i),(tx+.030,Y+.012+.0100*i,Z+.0585),(.0212,.0052,.005),GB,.0006)
    # feed: rounds come from the left out of the box
    box(n('Feed_Tray'),(tx-.083,Y+.215,Z+.000),(.056,.150,.005),GB,.001)
    for s in(-1,1): box(n('Feed_Side_%d'%(s+1)),(tx-.083,Y+.215+s*.075,Z+.024),(.056,.004,.050),GB,.001)
    box(n('Feed_Mouth'),(tx-.0563,Y+.215,Z+.022),(.0012,.142,.042),GP,0); box(n('Eject'),(tx+.0563,Y+.215,Z-.004),(.0014,.130,.030),GP,0); prof(n('Link_Chute'),tx+.056,tx+.084,[(Y+.150,Z+.018),(Y+.280,Z+.018),(Y+.280,Z+.040),(Y+.150,Z+.040)],GB,.002)
    for i in range(3):
        x,z=tx-.084-.0455*i,Z+.0255-.008*i*i; lathe(n('Round_%d'%i),[(0,0),(.0218,0),(.0218,.005),(.0200,.007),(.0200,.045),(0,.045)],'y',(x,Y+.155,z),CB,14); lathe(n('Shell_%d'%i),[(.0200,.045),(.0200,.080),(.0180,.092),(.0120,.106),(.0050,.111),(0,.111)],'y',(x,Y+.155,z),CG,14); lathe(n('Link_%d'%i),[(.0202,.016),(.0222,.016),(.0222,.034),(.0202,.034)],'y',(x,Y+.155,z),GB,12,caps=False)
    # charging handle right, back plate with buffer and solenoid
    box(n('Slot'),(tx+.0524,Y+.190,Z-.0005),(.0012,.300,.012),GP,0); box(n('Slide'),(tx+.060,Y+.335,Z-.001),(.016,.050,.022),GB,.003); tube(n('Charger'),fillet([(tx+.064,Y+.345,Z-.001),(tx+.096,Y+.345,Z-.001),(tx+.096,Y+.345,Z-.052)],.010),.0065,GB,10)
    prof(n('Back_Plate'),tx-.058,tx+.058,[(Y-.016,Z-.066),(Y+.002,Z-.066),(Y+.002,Z+.046),(Y-.016,Z+.046)],GB,.003); lathe(n('Buffer'),[(0,-.014),(.022,-.014),(.026,-.010),(.026,0),(0,0)],'y',(tx,Y-.015,Z-.002),GB,20); box(n('Solenoid'),(tx-.030,Y-.022,Z-.040),(.044,.014,.034),GB,.004)
    for i,(x,z) in enumerate(((-.047,.036),(.047,.036),(-.047,-.056),(.047,-.056))): lathe(n('Back_Screw_%d'%i),[(0,-.004),(.006,-.004),(.006,0)],'y',(tx+x,Y-.016,Z+z),GS,8)
    rivets(P+'A',.0562,[(Y+.030+.062*i,Z-.037) for i in range(7)]+[(Y+.030,Z+.031),(Y+.420,Z+.031),(Y+.450,Z+.031)],.0045)
    # front: trunnion block, recoil sleeves, ribbed barrel
    prof(n('Front_Block'),tx-.062,tx+.062,[(Y+.455,Z-.074),(Y+.540,Z-.066),(Y+.548,Z-.030),(Y+.540,Z+.030),(Y+.520,Z+.044),(Y+.455,Z+.044)],GB,.005)
    for s in(-1,1): lathe(n('Recoil_%d'%(s+1)),[(0,0),(.0150,0),(.0150,.075),(.0095,.079),(.0095,.118),(.0125,.120),(.0125,.130),(0,.130)],'y',(tx+s*.043,Y+.535,Z-.044),GB,16); cyl(n('Trunnion_%d'%(s+1)),.0130,.020,'x',(tx+s*.068,Y+.500,Z-.040),GS,16)
    lathe(n('Barrel_Nut'),[(0,0),(.0420,0),(.0420,.012),(.0360,.034),(.0320,.038),(0,.038)],'y',(tx,Y+.540,Z),GB,26)
    lathe(n('Barrel'),[(0,0),(.0290,0),(.0280,.215),(0,.215)],'y',(tx,Y+.570,Z),GS,26)
    r=.0335; nu=6; du=2*math.pi*r/nu
    lathe(n('Sleeve'),[(.0280,0),(.0335,.004),(.0335,.020),(.0350,.022),(.0350,.030),(.0335,.032),(.0335,.128)],'y',(tx,Y+.770,Z),GB,24,caps=False)
    outward(perf(n('Sleeve_Holes'),lambda u,v,d:(tx+(r-d)*math.sin(u/r),Y+.898+v,Z+(r-d)*math.cos(u/r)),nu,1,du,.045,(.0042,.0125),GB,.0045),lambda c:Vector((tx,c.y,Z)))
    lathe(n('Muzzle_Ring'),[(.0335,0),(.0335,.010),(.0325,.012),(.0225,.012),(.0205,.004),(.0205,-.12),(0,-.12)],'y',(tx,Y+.943,Z),GB,24)
    prof(n('Front_Sight'),tx-.0025,tx+.0025,[(Y+.505,Z+.042),(Y+.535,Z+.038),(Y+.528,Z+.072),(Y+.515,Z+.072)],GB,.0006)
    for s in(-1,1): prof(n('Front_Sight_Ear_%d'%(s+1)),*sorted((tx+s*.008,tx+s*.011)),[(Y+.500,Z+.042),(Y+.540,Z+.038),(Y+.532,Z+.076),(Y+.510,Z+.076)],GB,.0008)
    for i,y in enumerate((.470,.610)): box(n('Handle_Foot_%d'%i),(tx-.034,Y+y,Z+(.046 if i==0 else .036)),(.022,.018,.016),GB,.002)
    tube(n('Carry_Arm'),fillet([(tx-.034,Y+.470,Z+.050),(tx-.034,Y+.470,Z+.105),(tx-.034,Y+.610,Z+.105),(tx-.034,Y+.610,Z+.036)],.014),.0058,GB,9); ribbed(n('Carry_Grip'),(tx-.034,Y+.540,Z+.105),.0125,.092,8,GP)
for _g in GUNSET: {'M2':m2,'MG3':mg3,'MG5':mg5,'GMW':gmw}[_g]()        # the caller says which ones
