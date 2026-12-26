"""Second detail pass for the crew compartment, from photos 04 (operator's place), 15 (open door) and 33 (driver's place).
Executed by build_fennek_functional.py directly after fennek_interior.py, in the same namespace. Loose items are placed by eye."""
YEL=ORANGE; n1=set(O)
_in=BVHTree.FromObject(hull,bpy.context.evaluated_depsgraph_get())
def roof(x,y,h=0):
    """point h below the inner roof"""
    r=_in.ray_cast(Vector((x,y,1.35)),Vector((0,0,1)))[0]; return Vector((x,y,(r.z if r else 1.66)-h))
def screw(name,M,x,z,r=.006,m=STEEL): lcyl(name,M,(x,-.002,z),r,.005,m,6)
def hang(a,b,sag,n=8):
    a,b=Vector(a),Vector(b); return [a.lerp(b,i/n)-Vector((0,0,4*sag*(i/n)*(1-i/n))) for i in range(n+1)]
def cord(name,a,b,r=.011,turns=14): coil(name,a,b,r,turns,.0030)
def on(p,*n): attach(p,*[k+'*' for k in n])

# ---- console: side brackets with bolts, plugs, labelled cables, keyboard (photo 04)
def T_(M,dy=.05):                                      # the console was moved back after it was built
    return Matrix.Translation((0,-dy,0))@M
Ca,Cm,Ci,Ck=T_(Ma),T_(Mt),T_(Mi),T_(Mk)
for tag,Q,w,h,s in(('A',Ca,.335,.27,-1),('M',Cm,.300,.24,1)):
    for j,z in enumerate((-.075,.075)):
        lbox('CDet_Bracket_%s%d'%(tag,j),Q,(s*(w/2+.010),.040,z),(.008,.052,.055),IGREEN,.003)
        lcyl('CDet_Bolt_%s%d'%(tag,j),Q,(s*(w/2+.017),.040,z),.011,.008,STEEL,6,'x')
    lbox('CDet_Rail_'+tag,Q,(s*(w/2+.008),.060,0),(.006,.012,h*.92),IGREEN,.002)
cyl('CDet_Plug_A',.013,.030,'x',(-.366,.430,1.285),DARK,12); cyl('CDet_Label_A',.0100,.028,'z',(-.392,.432,1.225),YEL,10)
tube('CDet_Lead_A',fillet([(-.375,.430,1.285),(-.392,.432,1.285),(-.392,.432,1.150),(-.330,.425,1.150)],.018),.007,BLACK,8)
for i in range(4): lcyl('CDet_MonPlug_%d'%i,Cm,(-.09+.06*i,.050,.128),.012,.020,DARK,10,'z')
for i in(1,2): _p=Cm@Vector((-.09+.06*i,.05,.135)); tube('CDet_MonLead_%d'%i,fillet([_p,_p+Vector((0,.02,.035)),Vector((.02+.02*i,.47,1.585))],.02),.006,BLACK,7)
# raised keys and knobs keep their printed label
def key(name,k,Q,w,r,d=.006,m=BLACK):
    """r = printed rectangle in panel pixels (x0,y0,x1,y1)"""
    W_,H_=_PL[k][2:]; q=w/W_; x=((r[0]+r[2])/2-W_/2)*q; z=(H_/2-(r[1]+r[3])/2)*q; a,b=(r[2]-r[0])*q,(r[3]-r[1])*q
    lbox(name,Q,(x,-d/2,z),(a,d,b),m,.0008); X_,Y_=_PL[k][:2]; T_W,T_H=_PL['size']
    quad(name+'_Print',Q@Matrix.Translation((x,0,z)),a*.97,b*.97,PANEL,((X_+r[0]+1)/T_W,1-(Y_+r[3]-1)/T_H,(X_+r[2]-1)/T_W,1-(Y_+r[1]+1)/T_H),off=d+.0004)
def dial(name,k,Q,w,x,y,r,d=.016,m=BLACK,n=16):
    W_,H_=_PL[k][2:]; q=w/W_; lcyl(name,Q,((x-W_/2)*q,-d/2,(H_/2-y)*q),r*q,d,m,n); a=math.radians(50); M_=Q@Matrix.Translation(((x-W_/2)*q,-d,(H_/2-y)*q))
    lbox(name+'_Mark',M_,(math.cos(a)*r*q*.5,-.0004,math.sin(a)*r*q*.5),(r*q*.85,.0012,.0016),WHITE,0).rotation_euler.rotate_axis('Y',-a)
for i in range(16): x_,y_=44+73*(i%8),262+72*(i//8); key('CDet_Key_%d'%i,'keypad',Ck,.300,(x_,y_,x_+58,y_+54),.006,RED if i==7 else BLACK)
for i in range(3): key('CDet_KeyS_%d'%i,'keypad',Ck,.300,(490,48+62*i,600,94+62*i),.005)
for i in range(4): key('CDet_KeyI_%d'%i,'ircam',Ci,.300,(190+72*i,24,234+72*i,66),.005)
_con2=[o.name for o in set(O)-n1 if o.type=='MESH']; attach(con,*_con2)

# ---- driver: dash screws, sun visors, column, hand lever, net, hose clamps, knee pads (photo 33)
for i in range(4): key('Dash_Tyre_Key_%d'%i,'leftpanel',Ml,.245,(346,256+36*i,414,284+36*i),.005)
for i in(-1,1):
    c=roof(i*.36,1.235,.018); box('Visor_%d'%(i+1),c,(.40,.17,.014),DASH,.006,rot=(math.radians(4),0,0)); tube('Visor_Rod_%d'%(i+1),[c+Vector((-.19,.085,.004)),c+Vector((.19,.085,.004))],.005,STEEL,6)
    for j in(-1,1): box('Visor_Clip_%d%d'%(i+1,j+1),c+Vector((j*.15,.085,.012)),(.024,.024,.016),BLACK,.003)
box('Steering_Shroud',(0,1.311,1.028),(.095,.125,.085),BLACK,.022,rot=(math.radians(-68),0,0)); lathe('Steering_Badge',[(0,0),(.021,0),(.019,.003),(0,.0035)],'z',(0,0,.020),STEEL,20,parent=st)
tube('Hand_Lever',fillet([(.30,1.06,.50),(.30,1.08,.76),(.29,1.13,.86)],.06),.010,BLACK,8); lathe('Hand_Lever_Knob',[(0,-.055),(.014,-.052),(.019,-.03),(.019,.03),(.014,.052),(0,.055)],'y',(.288,1.155,.885),FOAM,12)
for i,(x,y,z) in enumerate(((.47,1.36,.94),(.47,1.15,.90),(.46,.98,.74))): cyl('Hose_Clamp_%d'%i,.010,.012,'y',(x,y,z),BLACK,10)
for i in range(7): tube('Foot_Net_V%d'%i,[(-.30+.028*i,1.548,.985),(-.30+.028*i,1.535,.86)],.0016,BLACK,3)
for i in range(5): tube('Foot_Net_H%d'%i,[(-.30,1.547-.0025*i,.98-.028*i),(-.132,1.547-.0025*i,.98-.028*i)],.0016,BLACK,3)
for x in(0,): 
    for i in range(4): box('Pedal_Rib_%d'%i,(0,1.612-.012*i,.568+.022*i),(.082,.008,.006),BLACK,.0015,rot=(math.radians(-28),0,0))
box('Foot_Rest',(-.20,1.50,.545),(.11,.16,.012),STEEL,.003,rot=(math.radians(35),0,0))

# headset, clipboard and torch lying in the tray (photo 33), second headset on a hook behind the driver
def headset(tag,M,boom=True):
    for i in(-1,1):
        o=lathe('Headset_%s_Cup_%d'%(tag,i+1),[(0,0),(.030,0),(.036,.008),(.036,.020),(.028,.034),(0,.036)],'x',(0,0,0),BLACK,18); bpy.context.view_layer.update(); o.matrix_world=M@Matrix.Translation((i*.054,0,0))@Matrix.Rotation(0 if i>0 else math.pi,4,'Z')
        o=lathe('Headset_%s_Pad_%d'%(tag,i+1),[(.018,0),(.034,0),(.036,-.008),(.030,-.016),(.018,-.014)],'x',(0,0,0),LEATHER,16,caps=False); bpy.context.view_layer.update(); o.matrix_world=M@Matrix.Translation((i*.054,0,0))@Matrix.Rotation(0 if i>0 else math.pi,4,'Z')
    for j,y in enumerate((-.012,.012)): tube('Headset_%s_Band_%d'%(tag,j),[M@Vector((.070*math.cos(a),y,.020+.105*math.sin(a))) for a in [math.pi*k/12 for k in range(13)]],.0035,STEEL,6)
    box_=lbox('Headset_%s_Top'%tag,M,(0,0,.124),(.075,.036,.012),LEATHER,.005)
    if boom: tube('Headset_%s_Boom'%tag,[M@Vector(p) for p in((-.086,0,-.01),(-.082,-.05,-.03),(-.055,-.092,-.045))],.0028,DARK,6); lbox('Headset_%s_Mic'%tag,M,(-.046,-.097,-.047),(.026,.014,.018),BLACK,.005)
headset('Tray',Matrix.Translation((-.375,1.155,.872))@Euler((math.radians(168),0,0)).to_matrix().to_4x4(),False)      # stands on its band against the front of the tray
# microphone boom over the corner of the tray; the green talk switch lies on the front rim, its cable hangs over the rim in a loop
tube('Headset_Tray_Boom',fillet([(-.296,1.135,.872),(-.296,1.185,.99),(-.292,1.192,1.075),(-.262,1.165,1.103)],.03),.0032,BLACK,8)
_d=(Vector((-.236,1.142,1.127))-Vector((-.266,1.169,1.099))).normalized(); tube('Headset_Tray_Foam',[Vector((-.266,1.169,1.099)),Vector((-.236,1.142,1.127))],.012,FOAM,12)
box('Headset_Tray_Switch',(-.410,1.222,1.0635),(.055,.036,.026),IGREEN,.004); box('Headset_Tray_Switch_Key',(-.410,1.222,1.078),(.030,.016,.004),BLACK,.0015)
for i in(-1,1): cyl('Headset_Tray_Switch_Gland_%d'%(i+1),.0075,.012,'x',(-.410+i*.032,1.222,1.0635),BLACK,10)
tube('Headset_Tray_Cable_0',fillet([(-.425,1.155,.905),(-.350,1.195,.990),(-.334,1.210,1.048),(-.332,1.225,1.057),(-.336,1.245,1.045),(-.360,1.262,1.005),(-.410,1.268,.985),(-.462,1.255,1.010),(-.468,1.235,1.052),(-.442,1.222,1.0635)],.010),.0045,BLACK,6)
tube('Headset_Tray_Cable_1',fillet([(-.378,1.222,1.0635),(-.362,1.205,1.058),(-.366,1.175,1.010),(-.385,1.130,.945),(-.390,.960,.880)],.012),.0045,BLACK,6)
box('Clipboard',(-.375,1.06,.733),(.165,.24,.004),DARK,.001); box('Clipboard_Paper',(-.375,1.055,.7365),(.148,.210,.002),WHITE,0); box('Clipboard_Clip',(-.375,1.168,.740),(.07,.018,.010),STEEL,.002)
box('Tray_Label',(-.4815,1.10,.95),(.002,.055,.030),YEL,0)
for i,y in enumerate((.80,1.17)): tube('Tray_Rim_%d'%i,[(-.480,y-.03,1.052),(-.480,y+.03,1.052)],.006,STEEL,6)

# ---- seats: piping, belt reels, buckles, slide rails and levers
for tag,x,y,z in(('Driver',0,.90,.70),('Left',-.46,.05,.70),('Right',.46,.05,.70)):
    f=FLOOR if y<.7 else .47
    for j in range(3): tube('Seat_%s_Seam_%d'%(tag,j),[(x-.125,y-.10+.10*j,z+.0455),(x+.125,y-.10+.10*j,z+.0455)],.0032,LEATHER,5)
    for j in range(4):
        zz=.17+.11*j; yy=y-.26+.0425+.176*(.33-zz)+.0025; tube('Seat_%s_Rib_%d'%(tag,j),[(x-.125,yy,z+zz),(x+.125,yy,z+zz)],.0032,LEATHER,5)
    for i in(-1,1):
        box('Seat_%s_Slide_%d'%(tag,i+1),(x+i*.115,y,f+.012),(.030,.42,.020),STEEL,.003); box('Seat_%s_Buckle_%d'%(tag,i+1),(x+i*.165,y-.135,z+.085),(.030,.022,.062),BLACK,.006,rot=(math.radians(-25),0,0)); box('Seat_%s_Release_%d'%(tag,i+1),(x+i*.165,y-.147,z+.112),(.018,.016,.010),RED,.002,rot=(math.radians(-25),0,0))
        cyl('Seat_%s_Reel_%d'%(tag,i+1),.026,.034,'x',(x+i*.10,y-.352,z+.50),BLACK,14)
    tube('Seat_%s_Lever'%tag,fillet([(x+.145,y+.10,z-.075),(x+.225,y+.13,z-.075),(x+.225,y+.21,z-.060)],.02),.006,STEEL,7); cyl('Seat_%s_Grip'%tag,.010,.05,'y',(x+.225,y+.215,z-.060),BLACK,10); box('Seat_%s_Pocket'%tag,(x,y-.352,z+.25),(.27,.030,.24),CLOTH,.010,rot=(math.radians(10),0,0))

# ---- doorway: rubber seal, sill plate, warning label, foam dimples, lock rods (photo 15)
for s,t in((-1,'L'),(1,'R')):
    xi=lambda z:sx(z)-WALL-.004; S_=inset(DOOR,-.018); S_=[(y,z) for y,z in S_]
    tube('Doorway_Seal_'+t,[(s*xi(z),y,z) for y,z in fillet(S_+[S_[0]],.02,2)[:-1]],.009,BLACK,6,closed=True)
    k=0
    for y,z in((.52,1.20),(.52,.86),(.07,1.22),(.05,.70),(.40,.45)):
        if abs(y-.30)<.3: o=cyl('Door_Dimple_%s%d'%(t,k),.012,.003,'x',(s*(xi(z)-.024),y,z),BLACK,12); k+=1
    tube('Door_Rod_'+t,[(s*(xi(.76)-.034),.505,.755),(s*(xi(.60)-.034),.49,.60),(s*(xi(.54)-.045),.45,.555)],.0045,DARK,6)
    box('Door_Bracket_'+t,(s*(xi(1.06)-.040),-.005,.93),(.030,.045,.060),IGREEN,.005); cyl('Door_Catch_'+t,.013,.035,'y',(s*(xi(1.06)-.058),-.005,.93),STEEL,10)
    attach(O['Pivot_Door_'+t],'Door_Dimple_'+t+'*','Door_Rod_'+t,'Door_Bracket_'+t,'Door_Catch_'+t)
    c=roof(s*.60,.80,.020)
    tube('Grab_%s'%t,fillet([c+Vector((0,-.11,.018)),c+Vector((-s*.012,-.11,-.030)),c+Vector((-s*.012,.11,-.030)),c+Vector((0,.11,.018))],.02),.009,BLACK,8)

# ---- under the roof: cable bundles with clamps, plugs, switch rows (photo 04)
for s in(-1,1):
    ys=(-.62,-.35,-.05,.20,.45,.70) if s<0 else (-.62,-.45,-.31)      # the turret ring fills the right side
    for j in range(3):
        P=[roof(s*(.70-.024*j),y,.011) for y in ys]; tube('Loom_%d%d'%(s+1,j),fillet(P,.03,2),.0085-.0015*(j%2),BLACK,7)
    for i,y in enumerate((-.50,-.20,.12,.42) if s<0 else (-.55,-.38)): c=roof(s*.676,y,.012); box('Loom_Clamp_%d%d'%(s+1,i),c,(.080,.014,.026),DARK,.003); cyl('Loom_Bolt_%d%d'%(s+1,i),.006,.006,'z',c+Vector((0,0,-.015)),STEEL,6)
for k,x in enumerate((-.265,-.10)):
    for i in(-1,1): cyl('Overhead_Plug_%d%d'%(k,i+1),.012,.024,'y',(x+i*.032,-.372,1.575),DARK,12)
    tube('Overhead_Lead_%d'%k,fillet([(x+.032,-.362,1.575),(x+.032,-.325,1.60),(x+.05,-.30,1.640)],.02),.007,BLACK,7)
    tube('Overhead_Switch_%d'%k,[(x-.02,-.487,1.555),(x-.02,-.512,1.548)],.0045,STEEL,6)
# ---- rear wall: radio plugs and knobs, fan, first-aid box, bottles, net roll, straps
for tag,z0 in(('93',1.42),('80',1.18)):
    Q=frame((.36,-.585,z0),0,180); k_='radio' if tag=='93' else 'radio2'
    for r_ in range(2):
        for i in range(6): x_=57+56*i; y_=168+58*r_; key('Radio_Key_%s%d%d'%(tag,r_,i),k_,Q,.36,(x_-23,y_-23,x_+23,y_+23),.005)
    for i,x_ in enumerate((450,560)): dial('Radio_Dial_%s%d'%(tag,i),k_,Q,.36,x_,170,33)
    if tag=='93':
        for i,x_ in enumerate((95,235,375,515)):
            lcyl('Radio_Socket_%d'%i,Q,((x_-320)*.36/640,-.005,(240-375)*.36/640),.024,.010,STEEL,16)
            if i!=2: lcyl('Radio_Plug_%d'%i,Q,((x_-320)*.36/640,-.024,(240-375)*.36/640),.017,.030,DARK,12)
    p=Vector((.4866,-.548,1.344)) if tag=='93' else Vector((.50,-.585,1.10)); tube('Radio_Lead_'+tag,fillet([p,p+Vector((0,.03,-.01)),p+Vector((.09,.02,-.10)),Vector((.612,-.60,z0-.25)),Vector((.612,-.62,.75))],.03),.007,BLACK,7)
box('First_Aid',(-.52,-.735,.98),(.24,.10,.17),IGREEN,.012); box('First_Aid_Lid',(-.52,-.683,.98),(.20,.006,.13),WHITE,.002)
for i in(-1,1): box('First_Aid_Latch_%d'%(i+1),(-.52+i*.07,-.681,1.055),(.022,.012,.022),STEEL,.002)
lathe('Net_Roll',[(0,-.17),(.055,-.168),(.066,-.15),(.066,.15),(.055,.168),(0,.17)],'x',(-.52,-.70,1.17),CLOTH,14)
for i in(-1,1): lathe('Net_Roll_Strap_%d'%(i+1),[(.0665,-.012),(.0695,-.012),(.0695,.012),(.0665,.012)],'x',(-.52+i*.09,-.70,1.17),BLACK,14,caps=False)
for z in(.56,.70): lathe('Fire_Band_%d'%round(z*100),[(.0555,-.010),(.060,-.010),(.060,.010),(.0555,.010)],'z',(-.33,-.735,z),STEEL,16,caps=False)
box('Fire_Handle',(-.33,-.735,.862),(.020,.085,.012),BLACK,.004)
headset('Rear',Matrix.Translation((-.13,-.615,1.12))@Euler((0,0,0)).to_matrix().to_4x4()); tube('Headset_Hook',fillet([(-.13,-.755,1.262),(-.13,-.60,1.262),(-.13,-.595,1.282)],.01),.005,STEEL,7)
# ---- floor: cable duct, tie-down rings, foot rests for the rear crew
box('Floor_Duct',(-.235,.12,FLOOR+.016),(.06,.98,.028),DARK,.006)
for i,(x,y) in enumerate(((-.66,.52),(.66,.52),(-.66,-.42),(.66,-.42))):
    box('Tie_Plate_%d'%i,(x,y,FLOOR+.012),(.06,.045,.008),STEEL,.002); tube('Tie_Ring_%d'%i,[(x+.020*math.cos(a),y,FLOOR+.016+.020*math.sin(a)) for a in [math.pi*q/8 for q in range(9)]],.004,STEEL,6)
# ---- upholstery and canvas: rounder edges with smooth shading (seen from less than a metre away)
for o in list(O):
    if o.type!='MESH' or not o.data.materials or o.data.materials[0] not in(LEATHER,CLOTH) or not o.name.startswith(('Seat_','Door_Bag','Net_Bag','Tray_Bag')): continue
    for m_ in o.modifiers:
        if m_.type=='BEVEL' and m_.width>=.015: m_.segments=4 if o.name.startswith('Seat_') else 3; m_.harden_normals=False; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); w_=o.modifiers.new('wn','WEIGHTED_NORMAL'); w_.keep_sharp=False; break
