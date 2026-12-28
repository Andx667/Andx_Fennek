"""Role kits: JFST (BAA II sensor head, UHF and satcom antenna, camera housing, intercom with cable reel), Pionier (stowage box in place of the sensor, strapped tray), MG5.
Shapes and positions were measured from photos of the real vehicles (+/- 5 cm). Executed by build_fennek_functional.py in its namespace; hidden by default."""
ROLE=bpy.data.collections.new('Roles'); sc.collection.children.link(ROLE); ROLE.hide_render=True
yy=my-.05; _e3=set(O); VIOLET=mat('Lens_Violet',(.10,.05,.34),.12); WEB=mat('Strap_Web',(.30,.31,.19),.9)
def plate(name,out,y0,y1,m,bevel=.004):      # (x,z) outline between two y
    k=len(out); return mesh(name,[(x,y,z) for y in(y0,y1) for x,z in out],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
def arc(cx,cz,r,a0,a1,n=6): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

# ==== JFST: BAA II, same axes as the first sensor head ====
ax0,ax1=mx-.190,mx-.072                                  # tall arm on the left, head to its right
lathe('BAA2_Turn_Ring',[(0,1.945),(.105,1.945),(.105,1.957),(.092,1.957),(.092,1.966),(0,1.966)],'z',(mx,my,0),DARK,28)
lathe('BAA2_Foot',[(0,1.966),(.112,1.966),(.118,1.972),(.118,1.998),(.104,2.010),(0,2.010)],'z',(mx,my,0),GREEN,28)
box('BAA2_Foot_Link',(mx-.095,yy+.02,1.988),(.19,.19,.044),GREEN,.006)
prof('BAA2_Arm',ax0,ax1,[(yy-.095,1.966),(yy+.095,1.966),(yy+.095,2.265)]+[(yy+.095*math.cos(a),2.265+.095*math.sin(a)) for a in(math.pi*q/8 for q in range(1,8))]+[(yy-.095,2.265)],GREEN,.008)
for i,(y,z) in enumerate(((yy-.07,1.99),(yy+.07,1.99),(yy-.07,2.26),(yy+.07,2.26))): bolt('Bolt_BAA2_%d'%i,(ax0,y,z),(-1,0,0),.008)
bx0,bx1,bz0,bz1=mx-.045,mx+.225,2.068,2.414; bcx,bcz=(bx0+bx1)/2,(bz0+bz1)/2; bf=yy+.135       # head box
box('BAA2_Head',(bcx,yy,bcz),(bx1-bx0,.27,bz1-bz0),GREEN,.010); box('BAA2_Head_Lid',(bcx,yy,bz1+.004),(bx1-bx0+.014,.285,.010),GREEN,.003); box('BAA2_Head_Belly',(bcx,yy,bz0-.006),(bx1-bx0-.05,.20,.012),GREEN,.004)
cyl('BAA2_Pivot',.060,.030,'x',(mx-.058,yy,2.225),DARK,24)
for n,c,s in(('T',(bcx,bf+.010,bz1-.010),(bx1-bx0,.024,.020)),('B',(bcx,bf+.010,bz0+.010),(bx1-bx0,.024,.020)),('L',(bx0+.010,bf+.010,bcz),(.020,.024,bz1-bz0)),('R',(bx1-.010,bf+.010,bcz),(.020,.024,bz1-bz0)),('M',(bcx,bf+.007,bcz-.020),(bx1-bx0-.03,.018,.016))): box('BAA2_Frame_'+n,c,s,GREEN,.003)
for n,x,z,r,m_ in(('Day',bcx+.010,bcz+.075,.060,LENS),('Thermal',bcx+.050,bcz-.095,.047,VIOLET),('Laser',bcx-.070,bcz-.100,.027,LENS)):
    lathe('BAA2_Lens_Ring_'+n,[(r,0),(r+.010,0),(r+.010,.010),(r,.014)],'y',(x,bf,z),DARK,26,caps=False); lathe('BAA2_Lens_'+n,[(0,.010),(r*.5,.008),(r*.85,.004),(r,.0)],'y',(x,bf+.001,z),m_,26,caps=False)
box('BAA2_Aux_Window',(bcx-.070,bf+.003,bcz-.052),(.040,.006,.022),BLACK,.002)
for i,z in enumerate((bcz+.12,bcz-.12)):
    for s,x in((-1,bx0-.004),(1,bx1+.004)): box('BAA2_Latch_%d_%d'%(i,s+1),(x,bf-.015,z),(.012,.030,.040),GREEN,.003)
box('BAA2_Back_Cap',(bcx+.03,yy-.143,bcz+.09),(.05,.020,.05),DARK,.006); cyl('BAA2_Back_Plug',.018,.018,'y',(bcx-.07,yy-.142,bcz-.10),DARK,14)
for i in range(4): box('BAA2_Back_Rib_%d'%i,(bcx+.05,yy-.137,bcz-.13+.022*i),(.12,.008,.008),GREEN,.001)
tube('BAA2_Cable',fillet([(mx-.030,yy-.10,2.31),(mx-.052,yy-.125,2.27),(mx-.058,yy-.115,2.20)],.02),.009,BLACK,8)

# ==== JFST: antennas at the rear edge ====
ux,uy=.585,-2.490
box('JF_UHF_Base',(ux,uy,1.635),(.125,.105,.170),GREEN,.010); lathe('JF_UHF_Flange',[(0,1.720),(.082,1.720),(.082,1.736),(.056,1.742),(.056,1.775),(.044,1.782),(0,1.782)],'z',(ux,uy,0),BLACK,24)
lathe('JF_UHF_Spring',[(0,1.780)]+[(.033+.007*(q%2),1.785+.011*q) for q in range(10)]+[(.030,1.895),(0,1.895)],'z',(ux,uy,0),BLACK,18)
lathe('JF_UHF_Tube',[(0,1.893),(.024,1.893),(.036,1.930),(.036,2.880),(.028,2.905),(.012,2.925),(0,2.925)],'z',(ux,uy,0),BLACK,18); lathe('JF_UHF_Rod',[(.006,2.92),(.0045,3.6),(.003,4.45)],'z',(ux,uy,0),BLACK,6)
for i in range(4): a=math.pi/4+math.pi/2*i; bolt('JF_Bolt_UHF_%d'%i,(ux+.068*math.cos(a),uy+.068*math.sin(a),1.736),(0,0,1),.008,BLACK)
wx,wy=-.370,-2.480
box('JF_XWing_Base',(wx,wy,1.645),(.090,.090,.180),GREEN,.008); lathe('JF_XWing_Mast',[(0,1.735),(.030,1.735),(.030,1.752),(.024,1.756),(.019,1.985),(.026,1.988),(.026,2.004),(0,2.004)],'z',(wx,wy,0),BLACK,16)
for i in range(4): a=math.pi/4+math.pi/2*i; box('JF_XWing_Arm_%d'%i,(wx+.150*math.cos(a),wy+.150*math.sin(a),1.996),(.270,.030,.012),BLACK,.003,rot=(0,0,a))
lathe('JF_XWing_Cap',[(0,2.004),(.030,2.004),(.026,2.014),(0,2.016)],'z',(wx,wy,0),BLACK,16)
for i in range(4): bolt('JF_Bolt_X_%d'%i,(wx+(-.03 if i%2 else .03),wy+(-.03 if i>1 else .03),1.735),(0,0,1),.006)
# camera housing of the 1A2, without its red ring
for n in('A2_Cam_Housing','A2_Cam_Hood','A2_Cam_Hinge_0','A2_Cam_Hinge_1','A2_Cam_Ball','A2_Cam_Lens','A2_Cam_IR','A2_Cam_Plug'):
    a=O[n]; o=O.new('JF_'+n[3:],a.data.copy()); col.objects.link(o); o.parent=root; o.matrix_world=a.matrix_world.copy()
    for m in a.modifiers:
        if m.type=='BEVEL': q=o.modifiers.new('Bevel','BEVEL'); q.width=m.width; q.segments=m.segments; q.limit_method=m.limit_method
# ---- rear door: intercom box, rack with the reel of field cable ----
rear=lambda z:-2.309-(z-.70)*.4975                       # the plate leans back towards the top
ix,iw,iz0,izt=.185,.128,.735,1.075; yf=rear(izt)-.050
ol=[(ix-iw,iz0),(ix+iw,iz0),(ix+iw,izt-.085)]+arc(ix+iw-.085,izt-.085,.085,0,90,4)[1:]+arc(ix-iw+.085,izt-.085,.085,90,180,4)+[]
k_=len(ol); mesh('JF_Intercom',[(x,rear(z)+.012,z) for x,z in ol]+[(x,yf,z) for x,z in ol],[tuple(range(k_)),tuple(range(k_,2*k_))]+[(i,(i+1)%k_,(i+1)%k_+k_,i+k_) for i in range(k_)],GREEN,bevel=.006)
_g=lambda s:[(ix+(x-ix)*s,(iz0+izt)/2+.012+(z-(iz0+izt)/2)*s*.86) for x,z in ol]; plate('JF_Intercom_Lid',_g(.93),yf-.016,yf+.002,GREEN,.005)
tube('JF_Intercom_Handle',fillet([(ix-.045,yf-.014,.905),(ix-.045,yf-.045,.895),(ix+.045,yf-.045,.895),(ix+.045,yf-.014,.905)],.012),.007,GREEN,8); box('JF_Intercom_Latch',(ix,yf-.024,.955),(.045,.018,.060),GREEN,.004)
for s in(-1,1): box('JF_Intercom_Hinge_%d'%(s+1),(ix+s*.07,yf-.012,iz0+.030),(.045,.020,.020),GREEN,.004)
rx0,rx1=-.285,.030; rk=lambda x,z,h:(x,rear(z)-h,z)
for i,z in enumerate((1.065,.905)): tube('JF_Rack_Bar_%d'%i,fillet([rk(rx0,z,-.005),rk(rx0,z,.125),rk(rx1,z,.125),rk(rx1,z,-.005)],.015),.009,GREEN,8)
for i,x in enumerate((rx0+.03,rx1-.03)): tube('JF_Rack_Post_%d'%i,[rk(x,1.065,.125),rk(x,.905,.125)],.007,GREEN,8); box('JF_Rack_Foot_%d'%i,rk(x-.03+.06*i,.985,.004),(.035,.018,.19),GREEN,.003,rot=(math.atan(.4975),0,0))
rc=Vector(((rx0+rx1)/2,rear(.985)-.068,.985))
cyl('JF_Reel_Core',.046,.205,'x',rc,BLACK,18); cyl('JF_Reel_Wire',.058,.180,'x',rc,DARK,22)
for i in range(8): lathe('JF_Reel_Turn_%d'%i,[(.057,-.009),(.0625,0),(.057,.009)],'x',rc+Vector((-.079+.0226*i,0,0)),BLACK,20,caps=False)
for s in(-1,1): lathe('JF_Reel_Flange_%d'%(s+1),[(0,-.004),(.074,-.004),(.074,.004),(0,.004)],'x',rc+Vector((s*.098,0,0)),GREEN,24)
tube('JF_Reel_Strap',[rk(rc.x,1.085,.002),rk(rc.x,1.075,.137),rk(rc.x,.90,.140),rk(rc.x,.885,.002)],.007,WEB,4)
# lashing straps along the upper edge
for i,x in enumerate((-.562,-.500,.385,.500)): box('JF_Strap_%d'%i,(x,-2.592,1.455),(.032,.007,.170),WEB,.002); box('JF_Strap_Clip_%d'%i,(x,-2.597,1.500),(.042,.012,.026),DARK,.002)

# ==== Pionier: stowage box over the sensor bay, along the left roof edge ====
PY=[(-.385,1.735),(-.83,1.735),(-2.300,1.581)]; top=lambda y:1.866 if y>-1.0 else 1.866-(-1.0-y)*.098
XL,XR,XF=-1.040,-.738,-.588                              # left side, right side beside the antenna, right side over the sensor bay
def ring_(z_,ins=0): return [(XL+ins,-.385-ins),(XF-ins,-.385-ins),(XF-ins,-.965+ins),(XR-ins,-1.055+ins),(XR-ins,-2.185),(XR-ins,-2.300+ins),(XL+ins,-2.300+ins),(XL+ins,-2.185)]
lo=[(x,y,zr(y)-.012) for x,y in ring_(0)]; hi=[(x,y,top(y)-(.085 if y<-2.25 else 0)) for x,y in ring_(0,.004)]
mesh('PI_Box',lo+hi,[tuple(range(8)),(8,9,10,11,12,15),(12,13,14,15)]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],GREEN,bevel=.005)
def roofpad(name,x0,x1,y0,y1,h0,h1,m,bevel=.004): return mesh(name,[(x,y,top(y)+h) for h in(h0,h1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,bevel=bevel)
roofpad('PI_Lid_Front',XL+.020,XF-.020,-.40,-.955,.000,.014,GREEN); roofpad('PI_Lid_Rear',XL+.020,XR-.018,-1.075,-2.150,.000,.014,GREEN)
roofpad('PI_Pad_Front',XL+.055,XF-.055,-.50,-.90,.013,.017,DARK,.001); roofpad('PI_Pad_Rear_0',XL+.050,XR-.045,-1.13,-1.46,.013,.017,DARK,.001); roofpad('PI_Pad_Rear_1',XL+.050,XR-.045,-1.78,-2.10,.013,.017,DARK,.001)
for i,y in enumerate((-.52,-.84,-1.20,-1.62,-2.04)): box('PI_Hinge_%d'%i,(XL+.028,y,top(y)+.016),(.034,.085,.020),GREEN,.004); cyl('PI_Hinge_Pin_%d'%i,.008,.100,'y',(XL+.010,y,top(y)+.020),DARK,8)
for i,(x,y) in enumerate(((XR-.055,-1.62),(XF-.050,-.68))): tube('PI_Handle_%d'%i,fillet([(x,y+.085,top(y)+.010),(x,y+.075,top(y)+.062),(x,y-.075,top(y)+.062),(x,y-.085,top(y)+.010)],.025),.010,GREEN,8)
for i,y in enumerate((-1.18,-1.40,-1.64,-1.88,-2.12)): bolt('PI_Bolt_R_%d'%i,(XR,y,zr(y)+.075),(1,0,0),.012)
for i,y in enumerate((-.50,-.74,-.98,-1.24,-1.50,-1.76,-2.02,-2.20)): bolt('PI_Bolt_L_%d'%i,(XL,y,zr(y)+.070),(-1,0,0),.012)
for i,y in enumerate((-.52,-.84)): bolt('PI_Bolt_F_%d'%i,(XF,y,zr(y)+.075),(1,0,0),.012)
for i,(x,y) in enumerate(((XR-.012,-1.30),(XR-.012,-1.96),(XF-.012,-.80))): box('PI_Latch_%d'%i,(x+.014,y,top(y)-.012),(.016,.050,.055),DARK,.003)
# strapped tray above the air intake, for lifting cushions and air hoses
RM=Mx.Translation(Vector((-.30,-1.24,1.982)))@Mx.Rotation(sl,4,'X')
def tr(o): o.matrix_world=RM@o.matrix_world; return o
def tbox(name,c,s,m=GREEN,b=.004,rot=(0,0,0)):
    o=box(name,c,s,m,b,rot); bpy.context.view_layer.update(); return tr(o)
tw,tl=.330,.375
tbox('PI_Tray_Floor',(0,0,.004),(tw*2,tl*2,.008))
for s in(-1,1):
    tbox('PI_Tray_Side_%d'%(s+1),(s*tw,0,.036),(.008,tl*2,.064)); tbox('PI_Tray_Lip_%d'%(s+1),(s*(tw+.010),0,.069),(.028,tl*2,.007)); tbox('PI_Tray_End_%d'%(s+1),(0,s*tl,.026),(tw*2,.008,.044))
    tbox('PI_Tray_Label_%d'%(s+1),(s*.16,-tl-.0055,.030),(.115,.003,.018),WHITE,0)
    for q in(-1,1):
        p=RM@Vector((s*(tw-.03),q*(tl-.03),0)); h=p.z-zr(p.y); cyl('PI_Tray_Post_%d%d'%(s+1,q+1),.014,h,'z',(p.x,p.y,p.z-h/2),GREEN,10); cyl('PI_Tray_Foot_%d%d'%(s+1,q+1),.030,.012,'z',(p.x,p.y,zr(p.y)+.006),GREEN,12)
for i,(y,h) in enumerate(((.18,.030),(-.17,.034))): tbox('PI_Cushion_%d'%i,(0,y,.008+h/2),(.58,.325,h),BLACK,.012)
tbox('PI_Cushion_2',(.02,.165,.052),(.50,.30,.026),BLACK,.011)
for i,x in enumerate((-.20,.02,.22)): tbox('PI_Strap_%d'%i,(x,0,.0745),(.034,tl*2+.02,.003),WEB,0); tbox('PI_Strap_Down_%d'%i,(x,-tl-.009,.040),(.034,.003,.070),WEB,0); tbox('PI_Strap_Front_%d'%i,(x,tl+.009,.040),(.034,.003,.070),WEB,0)
for i,y in enumerate((-.21,.20)): tbox('PI_Strap_X_%d'%i,(0,y,.0785),(tw*2+.05,.034,.003),WEB,0)
for i,(x,y) in enumerate(((-.20,-.29),(.22,-.29))): tbox('PI_Ratchet_%d'%i,(x,y,.090),(.046,.085,.026),DARK,.006); tbox('PI_Ratchet_Grip_%d'%i,(x,y+.055,.102),(.040,.060,.008),DARK,.003,rot=(math.radians(14),0,0))

# ==== MG5, 7.62 mm, without its stock ====
GUNSET=('MG5',); exec(compile(open(os.path.join(_h,'fennek_guns.py'),encoding='utf-8').read(),'fennek_guns.py','exec'))
bpy.context.view_layer.update()
_n=sorted((o for o in set(O)-_e3 if o.type=='MESH'),key=lambda o:o.name)
for o in _n:
    if o.name.startswith('Bolt_BAA2'): o.name='BAA2_'+o.name
attach(yaw,*[o.name for o in _n if o.name.startswith(('BAA2_Turn','BAA2_Foot','BAA2_Arm','BAA2_Bolt'))]); attach(tilt,*[o.name for o in _n if o.name.startswith('BAA2_') and not o.name.startswith(('BAA2_Turn','BAA2_Foot','BAA2_Arm','BAA2_Bolt'))])
attach(mount,*[o.name for o in _n if o.name.startswith('MG5_')]); point('Muzzle_MG5',(tx,y0+.741,Z0),mount,L90)
for o in _n: col.objects.unlink(o); ROLE.objects.link(o)
bpy.context.view_layer.update()
