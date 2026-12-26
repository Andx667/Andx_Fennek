"""Small parts of the 1530 weapon mount (1A1): screws, sockets, cables, cooling ribs, belt tray. Executed by build_fennek_functional.py after the mount itself. Arrangement estimated from photos."""
from mathutils import Matrix
# column: ribs, service cover, sockets
for s in(-1,1):
    prof('WS_Column_Rib_%d'%(s+1),*sorted((tx+s*.085,tx+s*.093)),[(cy-.118,TT+.021),(cy-.098,TT+.021),(cy-.045,1.965),(cy-.058,1.970)],GREEN,.001); prof('WS_Column_Rib2_%d'%(s+1),*sorted((tx+s*.085,tx+s*.093)),[(cy+.098,TT+.021),(cy+.120,TT+.021),(cy+.108,1.968),(cy+.092,1.968)],GREEN,.001)
    prof('WS_Column_Cover_%d'%(s+1),*sorted((tx+s*.085,tx+s*.090)),[(cy-.070,1.838),(cy+.082,1.838),(cy+.076,1.930),(cy-.038,1.930)],GREEN,.0015)
    for i,(y,z) in enumerate(((-.056,1.848),(.070,1.848),(.065,1.920),(-.030,1.920))): screw('WS_Column_Screw_%d_%d'%(s+1,i),(tx+s*.090,cy+y,z),(s,0,0),.0045)
    for i in range(5): a=math.pi*2*i/5+.4; screw('WS_Trunnion_Screw_%d_%d'%(s+1,i),(tx+s*.121,TY+.024*math.cos(a),TZ+.002+.024*math.sin(a)),(s,0,0),.0036)
    lathe('WS_Trunnion_Cap_%d'%(s+1),[(.034,0),(.034,.006),(.014,.006),(.012,.010),(0,.010)],'z',(tx+s*.115,TY,TZ+.002),GREEN,20,rot=aim((s,0,0)))
for i in (0,1,2,3,4,5,6,7,10,11): a=math.pi*2*i/12+.13; screw('WS_Column_Ring_%d'%i,(tx+.385*math.cos(a),ty+.385*math.sin(a),TT),(0,0,1),.0060)
for i,(x,y,z,d) in enumerate(((.105,-.150,1.850,(.6,-1,.1)),(-.060,.137,1.860,(0,1,.1)),(.050,.137,1.860,(0,1,.1)))): plug('WS_Socket_%d'%i,(tx+x*(1 if i else .6),cy+y*(1 if i else .85),z),d,.0120,.036)
tube('WS_Cable_2',fillet([(tx-.060,cy+.170,1.862),(tx-.085,cy+.185,1.840),(tx-.135,cy+.120,1.828),(tx-.150,cy-.010,1.822),(tx-.120,cy-.120,1.826)],.022),.0065,BLACK,7)
tube('WS_Cable_3',fillet([(tx+.050,cy+.170,1.862),(tx+.090,cy+.185,1.845),(tx+.108,cy+.110,1.900),(tx+.150,cy+.085,1.940)],.022),.0065,BLACK,7)
for i,x in enumerate((.12,.19,.33,.42)): screw('WS_Arm_Screw_%d'%i,(tx+x,cy-.022,1.955),(0,-1,0),.0055)
for i,(y,z) in enumerate(((cy+.0,1.945),(cy+.060,1.945),(TY,2.030))): screw('WS_Arm_Screw_O%d'%i,(SX+.125,y,z),(1,0,0),.0055)
# sight: covers, ribs, sockets
for s in(-1,1):
    prof('WS_Sight_Cover_%d'%(s+1),*sorted((SX+s*.095,SX+s*.0995)),[(ty+.095,2.075),(ty+.330,2.075),(ty+.388,2.205),(ty+.095,2.205)],GREEN,.0012)
    for i,(y,z) in enumerate(((.108,2.087),(.215,2.087),(.322,2.087),(.372,2.193),(.240,2.193),(.108,2.193))): screw('WS_Sight_Screw_%d_%d'%(s+1,i),(SX+s*.0995,ty+y,z),(s,0,0),.0040)
for i in range(8): box('WS_Sight_Fin_%d'%i,(SX-.063+.018*i,ty+.170,2.238),(.0045,.170,.014),GREEN,0)
for i,(x,y) in enumerate((( -.085,.065),(.085,.065),(-.085,.450),(.085,.450))): screw('WS_Sight_Hood_Screw_%d'%i,(SX+x,ty+y,2.232),(0,0,1),.0042)
plug('WS_Sight_Plug',(SX-.020,ty+.016,2.150),(0,-1,0),.0125,.036); tube('WS_Sight_Lead',fillet([(SX-.020,ty-.014,2.148),(SX-.030,ty-.045,2.120),(SX-.060,ty+.020,2.050),(SX-.090,ty+.150,2.050),(SX-.115,ty+.280,2.095)],.028),.0065,BLACK,7)
for i in range(6): a=math.pi*i/3; q_=Matrix.Rotation(_r[0],3,'X'); screw('WS_Lens_Screw_%d'%i,_p+q_@Vector((.0705*math.cos(a),.0155,.0705*math.sin(a))),_n,.0030)
# cradle with pierced cheeks
for s in(-1,1):
    outward(perf('WS_Cradle_Cheek_%d'%(s+1),(lambda s:lambda u,v,d:(tx+s*(.0850-d),ty+.215+u,2.060+v))(s),3,1,.250/3,.036,(.025,.010),GREEN,.005),lambda c:Vector((tx,c.y,c.z))); prof('WS_Cradle_In_%d'%(s+1),*sorted((tx+s*.0785,tx+s*.0800)),[(ty+.215,2.060),(ty+.465,2.060),(ty+.465,2.096),(ty+.215,2.096)],DARK,0)
    for i,y in enumerate((.455,)): screw('WS_Cradle_Screw_%d_%d'%(s+1,i),(tx+s*.085,ty+y,2.066),(s,0,0),.0045)
# ammunition box: pressed ribs, lid seam, latches; tray for the belt
for i,x in enumerate((-.21,.0,.21)): box('WS_Ammo_Rib_%d'%i,(tx+x,ty+.657,1.985 if i==1 else 1.990),(.090,.006,.070 if i==1 else .100),GREEN,.002)
prof('WS_Ammo_Lid',tx-.272,tx-.118,[(ty+.480,2.143),(ty+.660,2.143),(ty+.660,2.150),(ty+.480,2.150)],GREEN,.0015); prof('WS_Ammo_Lid_R',tx+.105,tx+.270,[(ty+.480,2.088),(ty+.660,2.088),(ty+.660,2.095),(ty+.480,2.095)],GREEN,.0015)
for i,(x,z) in enumerate(((-.24,2.118),(-.15,2.118),(.135,2.064),(.245,2.064))): box('WS_Ammo_Clip_%d'%i,(tx+x,ty+.6585,z),(.022,.007,.034),GS,.0012)
for i,(x,y) in enumerate([(x,y) for x in(-.262,-.128,.115,.260) for y in(.492,.648)]): screw('WS_Ammo_Screw_%d'%i,(tx+x,ty+y,2.150 if x<0 else 2.095),(0,0,1),.0040)
# feed can behind the box: the belt of the MG3 or the GMW runs over the roller and disappears under the hood. Everything here elevates with the gun
xo,xi,yb,yf=tx-.262,tx-.132,ty+.142,ty+.487; xm,ym=(xo+xi)/2,(yb+yf)/2
prof('WS_Ammo_Can_Out',xo,xo+.004,[(yb,2.030),(yb+.040,2.002),(yf,2.002),(yf,2.160),(yb,2.160)],GREEN,.001); prof('WS_Ammo_Can_In',xi-.004,xi,[(yb,2.030),(yb+.040,2.002),(yf,2.002),(yf,2.134),(yb,2.134)],GREEN,.001)
box('WS_Ammo_Can_Rear',(xm,yb+.002,2.081),(.130,.004,.106),GREEN,.001); box('WS_Ammo_Can_Front',(xm,yf-.002,2.075),(.130,.004,.118),GREEN,.001); box('WS_Ammo_Can_Floor',(xm,ym+.018,2.006),(.126,.300,.008),GREEN,.001); box('WS_Ammo_Can_Dark',(xm,ym,2.090),(.120,.334,.002),DARK,0)
sect('WS_Ammo_Can_Hood',yb,yf,[(xo,2.150),(xo,2.174),(xo+.020,2.198),(tx-.160,2.198),(tx-.160,2.194),(xo+.022,2.194),(xo+.004,2.172),(xo+.004,2.150)],GREEN,.0006)
for i,(a,b) in enumerate(((yb,yb+.004),(yf-.004,yf))): sect('WS_Ammo_Can_Cap_%d'%i,a,b,[(xo,2.128),(xo,2.174),(xo+.020,2.198),(tx-.160,2.198),(tx-.160,2.128)],GREEN,.0006)
cyl('WS_Ammo_Can_Roller',.0060,yf-yb-.012,'y',(xi-.002,ym,2.136),GS,12); box('WS_Ammo_Can_Lip',(tx-.160,ym,2.196),(.006,yf-yb,.008),GREEN,.001)
for i in range(3): prof('WS_Ammo_Can_Rib_%d'%i,xo-.004,xo,[(yb+.050+.105*i,2.018),(yb+.120+.105*i,2.018),(yb+.120+.105*i,2.128),(yb+.050+.105*i,2.128)],GREEN,.0015)
for i,(y,z) in enumerate(((yb+.020,2.142),(ym,2.142),(yf-.020,2.142))): screw('WS_Ammo_Can_Screw_%d'%i,(xo,y,z),(-1,0,0),.0040)
for i,y in enumerate((yb+.070,yf-.070)): cyl('WS_Ammo_Can_Hinge_%d'%i,.0045,.046,'y',(xo+.012,y,2.192),GS,10)
