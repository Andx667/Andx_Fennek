"""Crew compartment, reversing camera and markings. Executed by build_fennek_functional.py in its namespace.
References: refs 04, 15, 33 and the Bundeswehr gallery (driver's place, sliding console). Positions of the smaller boxes are estimates."""
import json
from mathutils import Matrix, Euler
_PL=json.load(open(os.path.join(_h,'panel_layout.json'))); _ML=json.load(open(os.path.join(_h,'marking_layout.json')))
PANEL=mat('Interior_Panels',(.05,.05,.05),.5); FOAM=mat('Interior_Foam',(.035,.035,.032),.95); LINER=mat('Interior_Liner',(.36,.37,.36),.9); DASH=mat('Interior_Dash',(.045,.055,.068),.65); LEATHER=mat('Seat_Leather',(.012,.013,.017),.45); CLOTH=mat('Canvas',(.115,.115,.07),.95); IGREEN=mat('Interior_Green',(.055,.085,.035),.55)
S_REAR=mat('Screen_Rear',(.05,.06,.055),.2); S_THERM=mat('Screen_Thermal',(.05,.05,.05),.2); S_WEAPON=mat('Screen_Weapon',(.2,.2,.18),.2); S_BMS=mat('Screen_BMS',(.10,.14,.16),.2); MARK=mat('Markings',(.8,.8,.76),.7); MIR=mat('Mirror_Glass',(.5,.55,.58),.03,1)
KEEPUV={'Interior_Panels','Screen_Rear','Screen_Thermal','Screen_Weapon','Screen_BMS','Markings'}
parent_of=lambda o:o.parent==root       # the root never moves: no need to refresh the whole scene for every small part
def quad(name,M,w,h,m,uv=(0,0,1,1),parent=root,off=0,rad=0):
    """textured rectangle in the local XZ plane, visible from -Y; rad rounds the corners"""
    c=[(0,0),(1,0),(1,1),(0,1)]
    if rad: c=[(abs(x-rad/w*(1-math.cos(t))) if a in(0,3) else 1-rad/w*(1-math.cos(t)),rad/h*(1-math.sin(t)) if a<2 else 1-rad/h*(1-math.sin(t))) for a,x in((0,0),(1,1),(2,1),(3,0)) for t in((math.pi/2*(k/6 if a%2==0 else 1-k/6)) for k in range(7))]
    me=bpy.data.meshes.new(name); me.from_pydata([((u-.5)*w,-off,(v-.5)*h) for u,v in c],[],[tuple(range(len(c)))]); me.materials.append(m); l=me.uv_layers.new(name='UVMap').data
    for i,(u,v) in enumerate(c): l[i].uv=(uv[0]+(uv[2]-uv[0])*u,uv[1]+(uv[3]-uv[1])*v)
    o=O.new(name,me); col.objects.link(o); o.parent=parent; (parent_of(o) or bpy.context.view_layer.update()); o.matrix_world=M; return o
def region(k,L=_PL):
    x,y,w,h=L[k]; W_,H_=L['size']; return (x/W_,1-(y+h)/H_,(x+w)/W_,1-y/H_)
def frame(c,pitch=0,yaw=0): return Matrix.Translation(c)@Euler((math.radians(pitch),0,math.radians(yaw))).to_matrix().to_4x4()
def lbox(name,M,c,s,m,bev=.004):
    o=box(name,(0,0,0),s,m,bev); (parent_of(o) or bpy.context.view_layer.update()); o.matrix_world=M@Matrix.Translation(c); return o
def lcyl(name,M,c,r,h,m,n=16,axis='y'):
    o=cyl(name,r,h,axis,(0,0,0),m,n); (parent_of(o) or bpy.context.view_layer.update()); o.matrix_world=M@Matrix.Translation(c); return o
def unit(name,k,M,w,d,m,bev=.008):
    """equipment box with a printed front"""
    h=w*_PL[k][3]/_PL[k][2]; lbox(name,M,(0,d/2,0),(w+.012,d,h+.012),m,bev); quad(name+'_Face',M,w,h,PANEL,region(k),off=.0012)
    return lambda x,y:((x/_PL[k][2]-.5)*w,(.5-y/_PL[k][3])*h)          # panel pixels -> local x, z
def coil(name,a,b,r=.016,turns=16,rad=.0032):
    a,b=Vector(a),Vector(b); d=(b-a); n=turns*7; u=d.orthogonal().normalized(); w=d.normalized().cross(u); tube(name,[a+d*(i/n)+(u*math.cos(2*math.pi*i/7)+w*math.sin(2*math.pi*i/7))*r for i in range(n+1)],rad,BLACK,4)
def pouch(name,M,w,h,d):
    lbox(name,M,(0,-d/2,0),(w,d,h),CLOTH,min(.022,d*.4)); lbox(name+'_Flap',M,(0,-d/2-.004,h*.27),(w*1.04,d*1.08,h*.50),CLOTH,min(.024,d*.42))
    for i in(-1,1): lbox(name+'_Strap_%d'%(i+1),M,(i*w*.27,-d-.008,-.02),(.022,.006,h*.80),CLOTH,.002)
# linings: foam on the walls, light perforated liner on the roof
hull.data.materials[1]=FOAM; hull.data.materials.append(LINER)
for p in hull.data.polygons:
    if p.material_index==1 and p.normal.z<-.8 and p.center.z>1.6: p.material_index=2
for l in leaf.values():
    for i,m in enumerate(l.data.materials):
        if m==INNER: l.data.materials[i]=IGREEN
# dashboard
M=frame((0,1.545,1.165),-9)
v=[(-1,.020,-.150),(-1,.004,.140),(-1,-.045,.150),(-1,-.045,.168),(-1,.215,.200),(-1,.215,-.150)]
for tag,x0,x1,mm in(('Main',-.66,.66,DASH),):
    k=len(v); mesh('Dash_Body',[M@Vector((x,y,z)) for x in(x0,x1) for _,y,z in v],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mm,bevel=.006)
box('Dash_Lower',(0,1.60,.93),(.97,.05,.20),INNER,.012); box('Dash_Lower_Tube',(0,1.56,.83),(.97,.07,.07),INNER,.03)
# all three units stay between the wheel boxes (x = +-.50), which would hide their outer corners from the driver
Mc=frame((-.010,1.545,1.165),-9); c_=unit('Dash_Cluster','cluster',Mc,.49,.03,DASH)
x,z=c_(945,50); lcyl('Dash_Hazard',Mc,(x,-.008,z),.0125,.016,RED)
for r_ in range(4):
    for q in range(2): x,z=c_(927+74*q,122+70*r_); lbox('Dash_Rocker_%d%d'%(r_,q),Mc,(x,-.004,z),(.021,.010,.019),ORANGE if (r_+q)%3 else BLACK,.002)
Ml=frame((-.385,1.505,1.165),-9,20); c_=unit('Dash_Left','leftpanel',Ml,.245,.05,DASH)
x,z=c_(111,185); lcyl('Dash_Winch_Stop',Ml,(x,-.014,z),.018,.026,RED,20); 
for i,(px,py,r_) in enumerate(((395,120,.0163),(490,230,.012),(490,340,.012))): x,z=c_(px,py); lcyl('Dash_Knob_%d'%i,Ml,(x,-.011,z),r_,.022,BLACK,16)
for i in range(5): x,z=c_(62+54*i,361); lbox('Dash_Switch_%d'%i,Ml,(x,-.004,z),(.0172,.010,.026),BLACK,.002)
Mm=frame((.366,1.503,1.170),-9,-20); c_=unit('Dash_Monitor','monitor',Mm,.245,.07,DASH); x,z=c_(204,168)
quad('Screen_Rear_View',Mm,.1664,.1331,S_REAR,off=.0035).location=Mm@Vector((x,0,z)); lbox('Dash_Monitor_Hood',Mm,(0,-.022,.139),(.25,.06,.008),DASH,.003)
for i in range(5): x,z=c_(81+60*i,357); lbox('Dash_Monitor_Key_%d'%i,Mm,(x,-.003,z),(.024,.008,.0166),(RED,RED,RED,BLACK,BLACK)[i],.002)
# defroster slots along the windscreen (photo 33): three long ones and a short one at each end for the side windows
for i,(x_,w_) in enumerate(((-.585,.110),(-.335,.300),(0,.300),(.335,.300),(.585,.110))):
    Mv=M@Matrix.Translation((x_,.150,.1945))@Matrix.Rotation(math.radians(7),4,'X'); lbox('Dash_Defrost_%d'%i,Mv,(0,0,-.001),(w_-.010,.040,.004),BLACK,0)
    for s_ in(-1,1): lbox('Dash_Defrost_Rim_%d%d'%(i,s_+1),Mv,(0,s_*.0235,.002),(w_,.005,.010),DASH,.0015); lbox('Dash_Defrost_End_%d%d'%(i,s_+1),Mv,(s_*(w_/2-.0025),0,.002),(.005,.046,.010),DASH,.0015)
    n_=round(w_/.0125); [lbox('Dash_Defrost_Fin_%d_%d'%(i,q),Mv,((q+.5-n_/2)*(w_-.012)/n_,0,.0035),(.0026,.043,.006),DARK,0) for q in range(n_)]; lbox('Dash_Defrost_Bar_%d'%i,Mv,(0,0,.0045),(w_-.010,.0030,.0045),DARK,0)
# steering wheel, stalks, pedals, selector
st=pivot('Pivot_Steering_Wheel',(0,1.267,1.147)); st.rotation_euler=(math.radians(20.7),0,0)      # place and tilt fit the hands of the crew animations (BTR-70): the hands follow this circle while steering; bpy.context.view_layer.update()
tube('Steering_Rim',[(.215*math.cos(a*math.pi/18),.215*math.sin(a*math.pi/18),0) for a in range(36)],.0155,LEATHER,8,parent=st,closed=True)
_o=[(-.075,-.055),(-.040,-.075),(.040,-.075),(.075,-.055),(.085,.03),(.06,.05),(-.06,.05),(-.085,.03)]; k=8
mesh('Steering_Hub',[(x*s_,y*s_,z) for z,s_ in((-.045,.55),(-.012,1),(.012,.94),(.020,.80)) for x,y in _o],[tuple(range(8)),tuple(range(24,32))]+[(8*l+i,8*l+(i+1)%8,8*l+8+(i+1)%8,8*l+8+i) for l in range(3) for i in range(8)],LEATHER,st,.004)
for i,(a,w_) in enumerate(((8,.040),(172,.040),(232,.045),(308,.045))): 
    a=math.radians(a); o=box('Steering_Spoke_%d'%i,(0,0,0),(.165,w_,.014),LEATHER,.005,parent=st); o.location=(.135*math.cos(a),.135*math.sin(a)-.01,-.004); o.rotation_euler=(0,0,a)
tube('Steering_Column',[(0,1.288,1.09),(0,1.335,.965),(0,1.56,.80)],.034,DARK,12); 
for i in(-1,1): tube('Steering_Stalk_%d'%(i+1),[(i*.03,1.300,1.062),(i*.155,1.307,1.069)],.008,BLACK,6); box('Steering_Stalk_Grip_%d'%(i+1),(i*.165,1.307,1.070),(.055,.018,.020),BLACK,.006)
for n,x,w_ in(('Accelerator',.16,.06),('Brake',.0,.09)): box('Pedal_'+n,(x,1.62,.60),(w_,.014,.11),STEEL if n=='Brake' else BLACK,.004,rot=(math.radians(-28),0,0)); tube('Pedal_Arm_'+n,[(x,1.632,.62),(x,1.70,.78)],.010,DARK,6)
Mg=frame((.585,1.33,1.225),-50,-14); lbox('Selector_Box',Mg,(0,.045,0),(.125,.09,.125),DASH,.01); quad('Selector_Plate',Mg,.118,.118,PANEL,region('shifter'),off=.0012); tube('Selector_Lever',[Mg@Vector((-.001,0,.01)),Mg@Vector((-.001,-.12,.035))],.007,STEEL,8); o=lcyl('Selector_Knob',Mg,(-.001,-.13,.037),.018,.05,BLACK,14)
# hand brake, blue air line, type plate, map tray with bag
tube('Hand_Brake',[(.33,.98,.60),(.33,1.10,.74)],.012,BLACK,8); tube('Air_Line',fillet([(.40,1.55,1.00),(.47,1.45,.95),(.47,1.15,.90),(.46,.95,.72),(.40,.86,.52)],.06),.006,mat('Hose_Blue',(.01,.06,.35),.5),6)
Mp=frame((.492,1.12,.86),0,-90); quad('Type_Plate',Mp,.11,.11,PANEL,region('plate'))
for n,c,s_ in(('F',(-.375,1.225,.88),(.20,.010,.34)),('B',(-.375,.745,.88),(.20,.010,.34)),('L',(-.475,.985,.88),(.010,.49,.34)),('R',(-.275,.985,.88),(.010,.49,.34)),('D',(-.375,.985,.72),(.20,.49,.010))): box('Tray_'+n,c,s_,IGREEN,.003)
pouch('Tray_Bag',frame((-.375,.86,.95),70),.17,.22,.13)
# seats
def seat(tag,x,y,z,head=True,m=LEATHER):
    box('Seat_%s_Pan'%tag,(x,y,z),(.40,.44,.09),m,.028)
    for i in(-1,1): box('Seat_%s_Side_%d'%(tag,i+1),(x+i*.195,y-.02,z+.022),(.07,.40,.10),m,.03); box('Seat_%s_Wing_%d'%(tag,i+1),(x+i*.185,y-.235,z+.33),(.07,.115,.44),m,.032,rot=(math.radians(10),0,0))
    box('Seat_%s_Back'%tag,(x,y-.26,z+.33),(.35,.085,.60),m,.035,rot=(math.radians(10),0,0))
    if head: box('Seat_%s_Head'%tag,(x,y-.335,z+.735),(.26,.08,.19),m,.035,rot=(math.radians(10),0,0)); [tube('Seat_%s_Post_%d'%(tag,i+1),[(x+i*.06,y-.31,z+.59),(x+i*.06,y-.33,z+.68)],.007,STEEL,6) for i in(-1,1)]
    box('Seat_%s_Shell'%tag,(x,y-.315,z+.30),(.37,.02,.58),IGREEN,.008,rot=(math.radians(10),0,0)); f_=FLOOR if y<.7 else .47
    box('Seat_%s_Base'%tag,(x,y,(z-.045+f_)/2),(.28,.32,z-.045-f_),IGREEN,.01)
    a=Vector((x+.10,y-.275,z+.56)); 
    for i,s_ in enumerate((-1,1)): mesh('Seat_%s_Belt_%d'%(tag,i),[Vector((x+s_*.10+q*.022,yy_,zz_)) for yy_,zz_ in((y-.262,z+.63),(y-.200,z+.55),(y-.165,z+.30),(y-.13,z+.085),(y-.06,z+.066)) for q in(-1,1)],[(2*i_,2*i_+1,2*i_+3,2*i_+2) for i_ in range(4)],BLACK).modifiers.new('t','SOLIDIFY').thickness=.003
    for i,s_ in enumerate((-1,1)): box('Seat_%s_Tongue_%d'%(tag,i),(x+s_*.10,y-.045,z+.070),(.036,.045,.007),DARK,.002)      # flat belt tongues
seat('Driver',0,.90,.70); seat('Left',-.46,.05,.70); seat('Right',.46,.05,.70)
# sliding console: two displays side by side, hung from a rail under the roof
con=pivot('Pivot_Console',(0,.47,1.62),axis='X',slide=.24); _c0=set(O)
for i in(-1,1): tube('Console_Rail_%d'%(i+1),[(-.60,.42+i*.05,1.628),(.60,.42+i*.05,1.628)],.011,STEEL,8)
_rail={o for o in set(O)-_c0}
box('Console_Carriage',(0,.47,1.612),(.20,.15,.022),IGREEN,.004); box('Console_Hanger',(0,.485,1.565),(.07,.05,.09),IGREEN,.006)
Ma=frame((-.170,.435,1.395),-6,6); c_=unit('Console_Computer','atm',Ma,.335,.085,IGREEN,.012); x,z=c_(394,293); quad('Screen_Weapon_View',Ma,.268,.201,S_WEAPON,off=.003).location=Ma@Vector((x,0,z))
for i in range(4): x,z=c_(405+66*i,580); lbox('Console_Key_%d'%i,Ma,(x,-.004,z),(.018,.010,.015),BLACK,.002)
Mk=frame((-.170,.385,1.165),-48,6); c_=unit('Console_Keypad','keypad',Mk,.300,.055,IGREEN,.01); x,z=c_(380,120); lcyl('Console_Dial',Mk,(x,-.008,z),.024,.018,BLACK,20)
Mt=frame((.165,.425,1.415),-4,-6); c_=unit('Console_Monitor','crt',Mt,.300,.10,IGREEN,.014); x,z=c_(310,240); quad('Screen_Thermal_View',Mt,.236,.187,S_THERM,off=.003,rad=.0165).location=Mt@Vector((x,0,z))
Mi=frame((.165,.400,1.185),-14,-6); c_=unit('Console_IR_Panel','ircam',Mi,.300,.09,IGREEN,.01)
for i,(px,py,r_) in enumerate(((80,60,24),(80,200,24),(80,330,24),(250,160,22),(250,290,22),(390,160,22),(390,300,26),(545,80,32),(545,210,22),(545,330,26))): x,z=c_(px,py); lcyl('Console_Knob_%d'%i,Mi,(x,-.009,z),r_*.00046,.018,BLACK,12)
box('Console_Stick_Base',(.165,.315,1.045),(.15,.13,.045),BLACK,.012); lathe('Console_Stick_Boot',[(.034,0),(.030,.012),(.033,.018),(.024,.030),(.026,.036),(.016,.048)],'z',(.165,.315,1.067),BLACK,14); tube('Console_Stick',[(.165,.315,1.10),(.165,.305,1.175)],.016,BLACK,10); lcyl('Console_Stick_Button',frame((.165,.303,1.185)),(0,0,0),.008,.014,RED,10,'z'); tube('Console_Arm',fillet([(.165,.36,1.03),(.165,.52,1.03),(.0,.53,1.20),(0,.50,1.55)],.06),.016,IGREEN,8)
coil('Console_Cord',(-.390,.40,1.12),(-.390,.47,1.59),.0095,38,.0024); tube('Console_Cord_End',fillet([(-.390,.40,1.125),(-.390,.395,1.09),(-.318,.385,1.09),(-.318,.385,1.13)],.015),.004,BLACK,6); tube('Console_Cable_0',fillet([(.10,.50,1.50),(.10,.53,1.57),(.02,.53,1.605)],.03),.011,BLACK,6)
_con=[o.name for o in set(O)-_c0-_rail if o.type=='MESH']; attach(con,*_con); con.location.y-=.05; bpy.context.view_layer.update()      # keeps clear of the driver's headrest
# under the roof
for i,(x,y,k) in enumerate(((-.265,-.44,'switchbox'),(-.10,-.44,'switchbox'))): Mo=frame((x,y,1.555),-25,0 if i else 0); unit('Overhead_Box_%d'%i,k,Mo,.12,.06,IGREEN)
lathe('Turret_Ring',[(.352,0),(.385,0),(.385,.03),(.352,.03)],'z',(tx,ty,1.652),STEEL,40,caps=False)
for i in(-1,1): tube('Roof_Cable_%d'%(i+1),fillet([(i*.10,1.20,1.655),(i*.10,.75,1.655),(i*.14-.1,.62,1.655),(i*.03-.1,-.70,1.655)],.05),.009,BLACK,6)
box('Roof_Lamp',(0,.74,1.655),(.09,.13,.03),BLACK,.006); box('Roof_Lamp_Glass',(0,.74,1.637),(.07,.11,.008),LAMP,.003)
coil('Radio_Cord',(.43,.98,1.655),(.44,.99,1.30),.0095,30,.0024); box('Radio_Handset',(.44,.99,1.215),(.026,.034,.17),BLACK,.008); box('Radio_Handset_Ear',(.427,.99,1.275),(.034,.046,.046),BLACK,.010); box('Radio_Handset_Mic',(.427,.99,1.155),(.034,.046,.046),BLACK,.010); lathe('Fire_Bottle',[(.0,0),(.05,.0),(.055,.02),(.055,.30),(.035,.345),(.016,.36),(.016,.40),(0,.40)],'z',(-.33,-.735,.44),RED,18)
# rear wall: radios, breakers, boxes
Mr=frame((.40,-.60,1.33),0,180)
unit('Radio_SEM93','radio',frame((.36,-.585,1.42),0,180),.36,.19,IGREEN); unit('Radio_SEM80','radio2',frame((.36,-.585,1.18),0,180),.36,.19,IGREEN); unit('Breaker_Panel','breaker',frame((-.10,-.755,1.42),0,180),.40,.04,DARK)
for i,z in enumerate((1.02,1.2745,1.5675)): box('Rack_Shelf_%d'%i,(.36,-.69,z),(.476,.22,.012),IGREEN,.003)
for i in(-1,1): box('Rack_Post_%d'%(i+1),(.36+i*.228,-.60,1.0),(.02,.02,1.15),IGREEN,.003)
for i in(-1,1): tube('Radio_Handle_%d'%(i+1),fillet([(.36+i*.17,-.585,1.50),(.36+i*.17,-.555,1.50),(.36+i*.17,-.555,1.34),(.36+i*.17,-.585,1.34)],.012),.005,STEEL,6)
for i,(x,z) in enumerate(((.25,.53),(.49,.53),(.37,.78))): box('Ammo_Can_%d'%i,(x,-.66,z),(.20,.28,.24),IGREEN,.008); box('Ammo_Can_Lid_%d'%i,(x,-.66,z+.125),(.212,.292,.018),IGREEN,.005); tube('Ammo_Can_Handle_%d'%i,fillet([(x,-.72,z+.13),(x,-.72,z+.165),(x,-.60,z+.165),(x,-.60,z+.13)],.015),.005,DARK,6)
pouch('Net_Bag_0',frame((-.12,-.775,1.12),0,180),.30,.24,.10); pouch('Net_Bag_1',frame((-.12,-.775,.80),0,180),.30,.26,.12)
for i in range(9): box('Floor_Rib_%d'%i,(0,-.62+.165*i,FLOOR+.004),(1.5,.030,.008),BLACK,.003)
# doors: foam lining, pouches, handle and lock
for s,t in((-1,'L'),(1,'R')):
    xi=lambda z:sx(z)-WALL-.003; P_=inset(DOOR,.055); k=len(P_)
    mesh('Door_Foam_'+t,[(s*(xi(z)-d_),y,z) for d_ in(0,.022) for y,z in P_],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],FOAM,bevel=.006)
    Md=lambda y,z:Matrix.Translation((s*(xi(z)-.024),y,z))@Euler((0,0,math.radians(-90*s))).to_matrix().to_4x4()@Euler((math.radians(-7.5),0,0)).to_matrix().to_4x4()   # local -Y points inwards
    N=('Door_Bag_Top_'+t,'Door_Bag_Mid_'+t,'Door_Bag_Low_'+t); pouch(N[0],Md(.38,1.22),.34,.24,.085); pouch(N[1],Md(.17,.86),.17,.21,.06); pouch(N[2],Md(.30,.62),.15,.20,.055)
    x=s*(xi(1.0)-.05); tube('Door_Lever_'+t,fillet([(s*(xi(.72)-.03),.50,.72),(s*(xi(.72)-.075),.50,.74),(s*(xi(1.0)-.075),.49,1.0),(s*(xi(1.0)-.03),.49,1.02)],.03),.011,BLACK,8); tube('Door_Pull_'+t,fillet([(s*(xi(.98)-.02),.12,.98),(s*(xi(1)-.07),.13,1.0),(s*(xi(1)-.07),.33,1.04),(s*(xi(1)-.02),.34,1.04)],.03),.011,LEATHER,8)
    cyl('Door_Lock_'+t,.03,.05,'x',(s*(xi(.72)-.035),.50,.72),STEEL,14); box('Door_Pump_'+t,(s*(xi(.52)-.045),.42,.52),(.05,.12,.07),IGREEN,.008)
    attach(O['Pivot_Door_'+t],'Door_Foam_'+t,'Door_Bag_Top_'+t+'*','Door_Bag_Mid_'+t+'*','Door_Bag_Low_'+t+'*','Door_Lever_'+t,'Door_Pull_'+t,'Door_Lock_'+t,'Door_Pump_'+t)
# reversing camera in the middle of the rear roof edge (small housing in photo 12)
_y=min((h.matrix_world@v.co).y for h in(hull,) for v in h.data.vertices); _bv=BVHTree.FromObject(hull,bpy.context.evaluated_depsgraph_get())
_hit=_bv.ray_cast(Vector((.07,-5,1.46)),Vector((0,1,0)))[0]; CY=_hit.y
box('Rear_Camera_Bracket',(.07,CY+.010,1.52),(.15,.05,.10),GREEN,.006); box('Rear_Camera_Housing',(.07,CY-.035,1.535),(.11,.09,.085),GREEN,.010); box('Rear_Camera_Hood',(.07,CY-.055,1.582),(.13,.13,.008),GREEN,.003); lathe('Rear_Camera_Ring',[(.022,0),(.031,0),(.031,.016),(.022,.012)],'y',(.07,CY-.096,1.535),BLACK,20,caps=False,rot=None); cyl('Rear_Camera_Lens',.0225,.006,'y',(.07,CY-.083,1.535),LENS,20)
for i in(-1,1): cyl('Rear_Camera_IR_%d'%(i+1),.007,.006,'y',(.07+i*.042,CY-.081,1.515),LAMP,10)
point('Camera_Rear',(.07,CY-.105,1.535),root,(math.radians(90+22),0,0))          # +Z looks backwards and 22 degrees down
for o in list(O):
    if o.name.startswith('Mirror_Glass'): o.data.materials[0]=MIR
# markings
def decal(name,o_,d_,w,h,k,up=Z,flip=False):
    """printed quad 2 mm above whatever the ray hits"""
    dg_=bpy.context.evaluated_depsgraph_get(); r=sc.ray_cast(dg_,Vector(o_),Vector(d_)); assert r[0],name; n=r[2].normalized(); r0=up.cross(n).normalized(); u0=n.cross(r0)
    if r0.length<.1: raise ValueError(name)
    B_=Matrix((r0,-n,u0)).transposed().to_4x4(); q=quad(name,Matrix.Translation(r[1]+n*.002)@B_,w,h,MARK,region(k,_ML)); print('DECAL',name,'on',r[4].name,[round(c,2) for c in r[1]]); return q
bpy.context.view_layer.update()
for s,t in((-1,'L'),(1,'R')): decal('Mark_Tyre_Rear_'+t,(s*4,-1.44,1.195),(-s,0,0),.10,.055,'tyre'); decal('Mark_Tyre_Front_'+t,(s*4,1.76,1.13),(-s,0,0),.10,.055,'tyre')   # tyre pressure labels (photos 11, 34)
for s,t in((-1,'L'),(1,'R')): decal('Mark_Cross_'+t,(s*4,-.6725,1.43),(-s,0,0),.19,.19,'cross')   # middle of the cross panel (photos 01, 11)
decal('Mark_MLC',(.312,5,.55),(0,-1,0),.21,.165,'mlc')          # bridge class under the bow (photos 10, 26)
decal('Mark_Winch',(.018,5,.848),(0,-1,0),.085,.0525,'winch')     # warning and type label beside the winch (photos 10, 20, 26, 31)
# tactical sign: fennek_reel.py
