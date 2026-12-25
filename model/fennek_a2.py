"""Fennek 1A2: FLW 200 weapon station and the A2 kit (bow guard with IR lights, jammer, rear camera, satellite dome).
Shapes and positions were measured from photos of the real vehicle (+/- 5 cm). Executed by build_fennek_functional.py in its namespace; hidden by default.
The gunner's hatch is fixed to the roof here; on the 1A1 it turns with the station."""
A2C=bpy.data.collections.new('A2'); sc.collection.children.link(A2C); A2C.hide_render=True
_e2=set(O); DOME=mat('Dome_Sand',(.52,.44,.32),.6); Mx=__import__('mathutils').Matrix
# ---- roof: ring plate with the hatch, same place as the 1530's turntable ----
for n in('WS_Turntable','Hatch_Lid_Gunner','Hatch_Hinge_Gunner','Hatch_Grip_Gunner','Hatch_Ring_Gunner','Hatch_Spring_Gunner'):
    if n not in O: continue
    a=O[n]; o=O.new('FLW_'+n.replace('WS_Turntable','Roof_Plate'),a.data); col.objects.link(o); o.parent=root; o.matrix_world=a.matrix_world.copy()
    for m in a.modifiers:
        if m.type=='BEVEL': q=o.modifiers.new('Bevel','BEVEL'); q.width=m.width; q.segments=m.segments; q.limit_method=m.limit_method
# ---- FLW 200, own bearing in front of the hatch ----
LVIO=mat('Lens_Coated',(.02,.16,.20),.06,.5)
fx,fy=.64,.66; FZ,FY=2.36,fy-.02; FG=2.40                 # bearing centre, trunnion, bore axis
_o=[(-.20,-.34),(.20,-.34),(.35,-.16),(.35,.16),(.20,.35),(-.20,.35),(-.35,.16),(-.35,-.16)]
def slab8(name,s,z0,z1,m=GREEN):
    return mesh(name,[(fx+x*s,fy+y*s,z) for z in(z0,z1) for x,y in _o],[tuple(range(8)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],m,bevel=.004)
def shell(n,s,x0,x1,ya,yb,za,zb,m=GREEN,t=.004):
    """four walls around a pocketed cover, open towards both x sides"""
    P=[(ya,za),(yb,za),(yb,zb),(ya,zb)]; Q=[(ya+t,za+t),(yb-t,za+t),(yb-t,zb-t),(ya+t,zb-t)]
    v=[(x,y,z) for x in(x0,x1) for y,z in P+Q]; return mesh(n,v,[f for i in range(4) for j in((i+1)%4,) for f in((i,j,j+8,i+8),(i+4,j+4,j+12,i+12),(i,j,j+4,i+4),(i+8,j+8,j+12,i+12))],m)
slab8('FLW_Base_Plate',1,1.810,1.834)
for i,(x,y) in enumerate(_o): cyl('FLW_Base_Foot_%d'%i,.022,.075,'z',(fx+x*.86,fy+y*.86,1.776),GREEN,10); bolt('Bolt_FLW_%d'%i,(fx+x*.90,fy+y*.90,1.834),(0,0,1),.010)
lathe('FLW_Base_Ring',[(.262,1.834),(.262,1.843),(.238,1.845),(.238,1.852),(.222,1.856),(.222,1.880),(.0,1.880)],'z',(fx,fy,0),GREEN,40)
for i in range(20): a=math.pi*i/10; screw('FLW_Base_Screw_%d'%i,(fx+.250*math.cos(a),fy+.250*math.sin(a),1.843),(0,0,1),.0055)
for i in range(20): a=math.pi*(i+.5)/10; box('FLW_Base_Rib_%d'%i,(fx+.229*math.cos(a),fy+.229*math.sin(a),1.866),(.014,.010,.024),GREEN,0,rot=(0,0,a))
lathe('FLW_Turn_Ring',[(.0,1.882),(.232,1.882),(.236,1.886),(.236,1.898),(.232,1.902),(.224,1.904),(.224,1.920),(.205,1.935),(.205,1.965),(0,1.965)],'z',(fx,fy,0),GREEN,44)
for i in range(4): a=math.pi*(i+.32)/2; box('FLW_Turn_Clamp_%d'%i,(fx+.238*math.cos(a),fy+.238*math.sin(a),1.893),(.024,.048,.026),GREEN,.003,rot=(0,0,a)); screw('FLW_Turn_Screw_%d'%i,(fx+.250*math.cos(a),fy+.250*math.sin(a),1.893),(math.cos(a),math.sin(a),0),.007)
prof('FLW_Body',fx-.19,fx+.19,[(fy-.20,1.950),(fy+.17,1.950),(fy+.23,2.02),(fy+.20,2.09),(fy+.05,2.105),(fy-.06,2.105),(fy-.20,2.05)],GREEN,.010)
# ammunition housing on the left: cast cover with two deep pockets, hinged lid with latches
box('FLW_Ammo_Left',(fx-.288,fy-.06,2.055),(.190,.392,.227),GREEN,.004); shell('FLW_Ammo_Wall',-1,fx-.4075,fx-.380,fy-.26,fy+.14,1.9375,2.1725)
outward(perf('FLW_Ammo_Cover',lambda u,v,d:(fx-.4075+d,fy-.256+u,1.9415+v),2,1,.196,.227,(.076,.082,.018),GREEN,.024),lambda c:Vector((fx-.3,c.y,c.z)))
for i,(y,z) in enumerate([(y,z) for z in(1.950,2.160) for y in(-.245,-.060,.125)]+[(-.245,2.055),(.125,2.055)]): screw('FLW_Ammo_Screw_%d'%i,(fx-.4075,fy+y,z),(-1,0,0),.0058)
box('FLW_Ammo_Left_Lid',(fx-.300,fy-.06,2.1775),(.212,.406,.010),GREEN,.002); prof('FLW_Ammo_Lid_Panel',fx-.375,fx-.225,[(fy-.225,2.182),(fy+.105,2.182),(fy+.095,2.187),(fy-.215,2.187)],GREEN,.0015)
for i,y in enumerate((-.19,.07)): cyl('FLW_Ammo_Hinge_%d'%i,.0065,.060,'y',(fx-.197,fy+y,2.182),GREEN,10); box('FLW_Ammo_Latch_%d'%i,(fx-.412,fy+y,2.158),(.012,.032,.046),GS,.003); tube('FLW_Ammo_Bail_%d'%i,fillet([(fx-.418,fy+y-.012,2.150),(fx-.424,fy+y-.012,2.184),(fx-.424,fy+y+.012,2.184),(fx-.418,fy+y+.012,2.150)],.004),.0022,GS,6)
tube('FLW_Ammo_Grip',fillet([(fx-.300,fy-.262,2.090),(fx-.300,fy-.292,2.090),(fx-.300,fy-.292,2.010),(fx-.300,fy-.262,2.010)],.010),.0050,DARK,8)
# drive housings left front and right, sockets and cables
prof('FLW_Drive_Front_L',fx-.370,fx-.200,[(fy+.135,1.950),(fy+.215,1.965),(fy+.240,2.010),(fy+.205,2.125),(fy+.135,2.145)],GREEN,.006); prof('FLW_Drive_Cover_L',fx-.3745,fx-.370,[(fy+.150,1.968),(fy+.205,1.978),(fy+.226,2.012),(fy+.196,2.108),(fy+.150,2.126)],GREEN,.0015)
for i,(y,z) in enumerate(((.157,1.977),(.203,1.986),(.216,2.016),(.190,2.100),(.157,2.116))): screw('FLW_Drive_Screw_L_%d'%i,(fx-.3745,fy+y,z),(-1,0,0),.0048)
prof('FLW_Drive_Right',fx+.185,fx+.335,[(fy-.20,1.945),(fy+.18,1.945),(fy+.23,2.03),(fy+.19,2.105),(fy-.14,2.105),(fy-.20,2.06)],GREEN,.008); prof('FLW_Drive_Cover_R',fx+.335,fx+.341,[(fy-.180,1.962),(fy+.165,1.962),(fy+.205,2.03),(fy+.175,2.088),(fy-.130,2.088),(fy-.180,2.050)],GREEN,.002)
for i,(y,z) in enumerate(((-.17,1.972),(-.085,1.972),(0,1.972),(.085,1.972),(.158,1.972),(.192,2.03),(.165,2.079),(.06,2.079),(-.04,2.079),(-.125,2.079),(-.17,2.045))): screw('FLW_Drive_Screw_R_%d'%i,(fx+.341,fy+y,z),(1,0,0),.0052)
for i in range(9): box('FLW_Drive_Fin_%d'%i,(fx+.262,fy-.110+.028*i,2.112),(.120,.006,.022),GREEN,0)
box('FLW_Label_R',(fx+.3425,fy-.055,2.032),(.0015,.090,.038),STEEL,.0004)
for i,(x,y,z,d,q) in enumerate(((-.335,-.262,1.985,(0,-1,0),[(-.335,-.325,1.980),(-.260,-.345,1.945),(-.175,-.262,1.945),(-.165,-.190,1.975)]),(-.265,-.262,1.985,(0,-1,0),[(-.265,-.318,1.982),(-.215,-.330,1.950),(-.135,-.255,1.935),(-.120,-.190,1.970)]),(.225,-.200,2.000,(0,-1,0),[(.225,-.262,1.995),(.190,-.292,1.955),(.125,-.250,1.935),(.110,-.190,1.970)]),(.295,-.200,2.000,(0,-1,0),[(.295,-.262,1.990),(.330,-.285,2.030),(.318,-.240,2.095),(.285,-.150,2.104)]),(-.330,.232,1.990,(0,1,-.1),[(-.330,.282,1.975),(-.345,.272,1.925),(-.300,.200,1.920),(-.170,.135,1.935)]),(-.260,.232,1.990,(0,1,-.1),[(-.260,.285,1.975),(-.245,.275,1.915),(-.190,.210,1.915),(-.120,.140,1.935)]))):
    plug('FLW_Socket_%d'%i,(fx+x,fy+y,z),d,.0125 if i%2 else .0150,.044); tube('FLW_Cable_%d'%i,fillet([(fx+x,fy+y+(.03 if d[1]>0 else -.03),z-.002)]+[(fx+a,fy+b_,c) for a,b_,c in q],.022),.0065 if i%2 else .0080,BLACK,7)
# yoke arms up to the trunnion, opened up with a triangular strut frame on the left
for s,t in((-1,'L'),(1,'R')):
    a_,b_=sorted((fx+s*.165,fx+s*.200)); prof('FLW_Yoke_'+t,a_,b_,[(fy-.035,2.10),(fy+.10,2.10),(FY+.065,FZ),(FY+.045,FZ+.055),(FY-.022,FZ+.055),(FY-.022,FZ)],GREEN,.005)
    a_,b_=sorted((fx+s*.200,fx+s*.206)); prof('FLW_Yoke_Rib_'+t,a_,b_,[(fy-.028,2.105),(fy-.010,2.105),(FY-.004,FZ-.05),(FY+.040,FZ-.05),(fy+.074,2.105),(fy+.092,2.105),(FY+.060,FZ),(FY-.016,FZ)],GREEN,.0015)
    lathe('FLW_Trunnion_'+t,[(0,0),(.055,0),(.055,.022),(.050,.026),(.036,.026),(.034,.032),(.020,.032),(.018,.026),(0,.026)],'z',(fx+s*.200,FY,FZ),GREEN,26,rot=aim((s,0,0)))
    for i in range(6): a=math.pi*i/3+.3; screw('FLW_Trunnion_Screw_%s_%d'%(t,i),(fx+s*.226,FY+.043*math.cos(a),FZ+.043*math.sin(a)),(s,0,0),.0045)
    box('FLW_Yoke_Foot_'+t,(fx+s*.182,fy+.03,2.108),(.062,.190,.018),GREEN,.003)
    for i,y in enumerate((-.045,.105)): screw('FLW_Yoke_Screw_%s_%d'%(t,i),(fx+s*.182,fy+y,2.117),(0,0,1),.0075)
for i,(p,q) in enumerate((((-.226,.125,2.185),(-.226,.020,FZ-.030)),((-.226,-.185,2.185),(-.226,-.060,FZ-.030)))): tube('FLW_Strut_%d'%i,[(fx+p[0],fy+p[1],p[2]),(fx+q[0],fy+q[1],q[2])],.0105,GREEN,10); box('FLW_Strut_Foot_%d'%i,(fx+p[0],fy+p[1],2.187),(.030,.040,.014),GREEN,.002)
# ammunition trough: open at the gun, covered further down
ca=Vector((fx-.205,0,2.358)); cd=(Vector((-.355,0,-.252))).normalized(); cn=Vector((cd.z,0,-cd.x))*(-1 if cd.x>0 else 1); cn=cn if cn.z>0 else -cn; CL=.430; Cp=lambda u,h,y:ca+cd*u+cn*h+Vector((0,y,0))
def trough(n,u0,u1,h0,h1,ya,yb,m=GREEN,bv=.001): return mesh(n,[Cp(u,h,y) for y in(ya,yb) for u,h in((u0,h0),(u1,h0),(u1,h1),(u0,h1))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,bevel=bv)
yA,yB=fy-.290,fy-.062
trough('FLW_Chute',0,CL,0,.004,yA,yB)
for i,(y,s) in enumerate(((yA,1),(yB,-1))): outward(perf('FLW_Chute_Side_%d'%i,(lambda y,s:lambda u,v,d:Cp(u,v,y+s*d))(y,s),5,1,CL/5,.062,(.030,.017),GREEN,.004),lambda c:Vector((c.x,(yA+yB)/2,c.z))); outward(perf('FLW_Chute_Inner_%d'%i,(lambda y,s:lambda u,v,d:Cp(u,v,y+s*(.004-d)))(y,s),5,1,CL/5,.062,(.030,.017),GREEN,.0001),lambda c:Vector((c.x,2*y-(yA+yB)/2,c.z))); trough('FLW_Chute_Rim_%d'%i,0,CL,.062,.066,min(y,y+s*.014),max(y,y+s*.014))
trough('FLW_Chute_Cover',.150,CL,.066,.071,yA,yB); trough('FLW_Chute_Cover_Panel',.180,CL-.030,.071,.0745,yA+.030,yB-.030,GREEN,.0012); trough('FLW_Chute_Lip',CL,CL+.006,-.012,.078,yA-.010,yB+.010);
cyl('FLW_Chute_Roller',.0085,yB-yA-.01,'y',Cp(.012,.010,(yA+yB)/2),GS,12); tube('FLW_Chute_Handle',fillet([Cp(.200,.072,yB-.02),Cp(.200,.125,yB-.02),Cp(.330,.125,yB-.02),Cp(.330,.072,yB-.02)],.014),.0055,DARK,8)
for i in range(4): u=.185+.205*(i%2); screw('FLW_Chute_Screw_%d'%i,Cp(u,.071,yA+.012 if i<2 else yB-.012),cn,.0045)
lathe('FLW_Chute_Spring',[q for i in range(11) for q in((.0060,.007*i),(.0085,.0035+.007*i))],'z',Cp(.080,.074,yA+.012),GS,10,rot=aim(cd),caps=False)
mesh('FLW_Chute_Foot',[(x,y,z) for y in(yA+.02,yB-.02) for x,z in((fx-.560,2.150),(fx-.400,2.186),(fx-.400,2.180),(fx-.560,2.100))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],GREEN,bevel=.002)
for i,y in enumerate((yA+.004,yB-.004)): tube('FLW_Chute_Strut_%d'%i,[(fx-.236,y,2.184),Cp(.105,0,y)],.0075,GREEN,8)
# basket for empty cases behind the gun
_b=[(-.17,-.27),(.17,-.27),(.17,-.45),(-.17,-.45)]; _t=[(-.20,-.24),(.20,-.24),(.20,-.49),(-.20,-.49)]
v=[(fx+x,fy+y,1.965) for x,y in _b]+[(fx+x,fy+y,2.040) for x,y in _t]+[(fx+x*.94,fy-.365+(y+.365)*.90,2.040) for x,y in _t]+[(fx+x*.94,fy-.365+(y+.365)*.90,1.977) for x,y in _b]
f=[(0,1,2,3),(12,13,14,15)]+[(i+4*l,(i+1)%4+4*l,(i+1)%4+4*l+4,i+4*l+4) for l in range(3) for i in range(4)]; mesh('FLW_Basket',v,f,GREEN,bevel=.002)
tube('FLW_Basket_Rim',[(fx+x*1.01,fy-.365+(y+.365)*1.01,2.041) for x,y in _t],.0055,GREEN,8,closed=True)
for s in(-1,1):
    box('FLW_Basket_Arm_%d'%(s+1),(fx+s*.13,fy-.25,2.012),(.03,.14,.03),GREEN,.003); screw('FLW_Basket_Screw_%d'%(s+1),(fx+s*.13,fy-.225,2.027),(0,0,1),.006)
    for i in range(3): prof('FLW_Basket_Rib_%d_%d'%(s+1,i),fx+s*(.055+.045*i)-.003,fx+s*(.055+.045*i)+.003,[(fy-.452,1.968),(fy-.489,2.034),(fy-.494,2.034),(fy-.459,1.966)],GREEN,.0005)
# elevating part: cradle with pierced cheeks, gun drive on the left
box('FLW_Cradle',(fx,fy+.02,2.292),(.150,.44,.012),GREEN,.003); box('FLW_Cradle_Front',(fx,fy+.215,2.300),(.170,.030,.032),DARK,.004)
for s in(-1,1):
    outward(perf('FLW_Cradle_Cheek_%d'%(s+1),(lambda s:lambda u,v,d:(fx+s*(.0790-d),fy-.200+u,2.284+v))(s),5,1,.088,.036,(.026,.010),GREEN,.005),lambda c:Vector((fx,c.y,c.z))); prof('FLW_Cradle_Cheek_In_%d'%(s+1),*sorted((fx+s*.0725,fx+s*.0740)),[(fy-.200,2.284),(fy+.240,2.284),(fy+.240,2.320),(fy-.200,2.320)],DARK,0); prof('FLW_Cradle_Edge_%d'%(s+1),*sorted((fx+s*.0725,fx+s*.0800)),[(fy-.202,2.318),(fy+.242,2.318),(fy+.242,2.323),(fy-.202,2.323)],GREEN,.001)
    for i,y in enumerate((-.19,.228)): screw('FLW_Cradle_Screw_%d_%d'%(s+1,i),(fx+s*.0795,fy+y,2.302),(s,0,0),.0055)
box('FLW_Axle',(fx,FY,2.268),(.33,.07,.045),GREEN,.008)
for s in(-1,1): box('FLW_Axle_Cheek_%d'%(s+1),(fx+s*.145,FY,2.318),(.022,.09,.13),GREEN,.005); [screw('FLW_Axle_Screw_%d_%d'%(s+1,i),(fx+s*.134,FY+y,z),(-s,0,0),.005) for i,(y,z) in enumerate(((-.030,2.365),(.030,2.365)))]
sxw,sy0,sy1,sz0,sz1=fx+.465,fy-.24,fy+.26,2.262,2.585; _bx=lambda n,c,s,m=GREEN,b=.004:box(n,c,s,m,b)
sL,sR=sxw-.21,sxw+.21
# sight: housing, front plate set back under a hood, three openings with coated glass
prof('FLW_Sight',sL,sR,[(sy0,sz0+.02),(sy0+.03,sz0),(sy1-.055,sz0),(sy1-.028,sz0+.030),(sy1-.028,sz1-.005),(sy0,sz1-.005)],GREEN,.005)
_bx('FLW_Sight_Lid',(sxw,fy+.010,sz1+.001),(.436,.540,.010),GREEN,.002); prof('FLW_Sight_Lid_Panel',sL+.035,sR-.035,[(sy0+.045,sz1+.005),(sy1-.060,sz1+.005),(sy1-.066,sz1+.0095),(sy0+.051,sz1+.0095)],GREEN,.0015)
for s,x in((-1,sL),(1,sR)): prof('FLW_Sight_Hood_%d'%(s+1),*sorted((x,x-s*.008)),[(sy1-.030,sz0+.030),(sy1+.004,sz0+.042),(sy1+.012,sz1-.004),(sy1-.030,sz1-.004)],GREEN,.001)
_bx('FLW_Sight_Sill',(sxw,sy1-.010,sz0+.040),(.418,.036,.008),GREEN,.0015)
outward(perf('FLW_Sight_Front',lambda u,v,d:(sL+.008+u,sy1-.012-d,sz0+.044+v),3,1,.404/3,.272,(.047,.060,.013),GREEN,.014,skip=()),lambda c:Vector((c.x,fy,c.z)))
for i in range(3):
    x=sL+.008+.404/3*(i+.5); oct_=i==1; lathe('FLW_Lens_Ring_%d'%i,[(.040,0),(.0475,0),(.0475,.007),(.044,.009),(.040,.007)],'y',(x,sy1-.026,sz0+.180),DARK,8 if oct_ else 24,caps=False)
    _bx('FLW_Lens_Back_%d'%i,(x,sy1-.0255,sz0+.180),(.100,.004,.126),BLACK,0); cyl('FLW_Lens_%d'%i,.0405,.004,'y',(x,sy1-.0215,sz0+.180),LVIO if i==0 else LENS,8 if oct_ else 24)
for i,(x,z) in enumerate([(x,z) for x in(.016,.142,.278,.404) for z in(.058,.302)]): screw('FLW_Sight_Front_Screw_%d'%i,(sL+x,sy1-.012,sz0+z),(0,1,0),.0045)
for i,x in enumerate((-.155,0,.155)): cyl('FLW_Sight_Hinge_%d'%i,.0085,.070,'x',(sxw+x,sy1+.008,sz1+.007),GREEN,12); cyl('FLW_Sight_Hinge_Pin_%d'%i,.0042,.080,'x',(sxw+x,sy1+.008,sz1+.007),GS,8)
# outer side: cover with screws and two latches, name plate; rear: cooling ribs and sockets
prof('FLW_Sight_Cover',sR,sR+.005,[(sy0+.035,sz0+.040),(sy1-.075,sz0+.040),(sy1-.060,sz0+.060),(sy1-.060,sz1-.040),(sy0+.035,sz1-.040)],GREEN,.0015)
for i,(y,z) in enumerate([(y,z) for y in(.047,.155,.262,.370,.425) for z in(.057,.270)]+[(.047,.163),(.425,.163)]): screw('FLW_Sight_Screw_%d'%i,(sR+.005,sy0+y,sz0+z),(1,0,0),.0048)
_bx('FLW_Sight_Label',(sR+.0055,sy0+.150,sz0+.210),(.0015,.085,.036),STEEL,.0004)
for i in range(2): _bx('FLW_Sight_Latch_%d'%i,(sR+.004,sy0+.11+.26*i,sz1-.012),(.010,.034,.038),GS,.002)
for i in range(11): _bx('FLW_Sight_Fin_%d'%i,(sL+.035+.0265*i,sy0-.010,sz0+.185),(.005,.026,.215),GREEN,0)
_bx('FLW_Sight_Back',(sR-.050,sy0-.008,sz0+.200),(.070,.020,.160),GREEN,.004)
for i,z in enumerate((.150,.215)): plug('FLW_Sight_Plug_%d'%i,(sR-.050,sy0-.018,sz0+z),(0,-1,0),.0135,.040)
for i in range(3): _bx('FLW_Sight_Foot_%d'%i,(sL+.06+.145*i,fy-.02,sz0-.006),(.050,.300,.014),GREEN,.003)
_bx('FLW_Sight_Mount',(fx+.236,FY,2.405),(.038,.22,.20)); _bx('FLW_Sight_Electronics',(fx+.222,fy-.03,2.530),(.052,.30,.07),GREEN,.005)
for i,(y,z) in enumerate(((-.085,2.325),(.085,2.325),(-.085,2.480),(.085,2.480))): screw('FLW_Sight_Mount_Screw_%d'%i,(fx+.217,FY+y,z),(-1,0,0),.0075)
tube('FLW_Sight_Cable',fillet([(sR-.050,sy0-.055,sz0+.150),(sR-.055,sy0-.085,sz0+.080),(sxw-.05,sy0-.055,2.250),(fx+.285,fy-.17,2.240),(fx+.262,fy-.10,2.290)],.04),.0095,BLACK,8); tube('FLW_Sight_Cable_2',fillet([(sR-.050,sy0-.055,sz0+.215),(sR-.080,sy0-.080,sz0+.060),(sxw-.03,sy0-.045,2.240),(fx+.300,fy-.15,2.228),(fx+.268,fy-.07,2.290)],.04),.0065,BLACK,8)
# six smoke launchers in front, they turn with the station: clamp, igniter lead, ribbed cap on a chain
FT=[(-.280,.215,1.985,-22),(-.105,.255,1.985,-10),(.105,.255,1.985,10),(.280,.215,1.985,22),(-.160,.170,2.150,-8),(.160,.170,2.150,8)]
for i,(x,y,z,yaw_) in enumerate(FT):
    r_=(math.radians(-48),0,math.radians(-yaw_)); q=Mx.Rotation(r_[2],4,'Z')@Mx.Rotation(r_[0],4,'X'); p=Vector((fx+x,fy+y,z)); Lp=lambda a,b_,c:p+q@Vector((a,b_,c))
    lathe('FLW_Smoke_%d'%i,[(0,-.060),(.030,-.060),(.032,-.052),(.046,-.050),(.056,-.032),(.058,-.010),(.058,.020),(.0505,.026),(.0505,.080),(.0545,.082),(.0545,.092),(.0505,.094),(.0505,.170),(0,.170)],'z',p,GREEN,20,rot=r_)
    lathe('FLW_Smoke_Clamp_%d'%i,[(.0510,.034),(.0560,.034),(.0560,.056),(.0510,.056)],'z',p,GREEN,20,rot=r_,caps=False); box('FLW_Smoke_Lug_%d'%i,Lp(.060,0,.045),(.020,.024,.020),GREEN,.002,rot=r_); screw('FLW_Smoke_Lug_Screw_%d'%i,Lp(.062,-.012,.045),q@Vector((0,-1,0)),.005)
    lathe('FLW_Smoke_Cap_%d'%i,[(.050,.150),(.0555,.150),(.0555,.166),(.0580,.168),(.0580,.206),(.0545,.212),(.0480,.212),(.0465,.208),(.0120,.208),(.0100,.214),(0,.214)],'z',p,DARK,22,rot=r_)
    for k in range(6): a=math.pi*k/3+.2; box('FLW_Smoke_Notch_%d_%d'%(i,k),Lp(.0580*math.cos(a),.0580*math.sin(a),.188),(.004,.010,.030),DARK,0,rot=(q@Mx.Rotation(a,4,'Z')).to_euler())
    lathe('FLW_Smoke_Loop_%d'%i,[(.0085,0),(.0110,0),(.0110,.0025),(.0085,.0025)],'y',Lp(0,0,.222),GS,12,rot=(q@Mx.Rotation(.5,4,'Z')).to_euler(),caps=False)
    tube('FLW_Smoke_Chain_%d'%i,[Lp(.006,0,.226),Lp(.034,-.010,.228),Lp(.062,-.020,.200),Lp(.070,-.024,.140),Lp(.066,-.018,.085),Lp(.054,-.010,.060)],.0018,GS,5); tube('FLW_Smoke_Lead_%d'%i,fillet([Lp(0,0,-.056),Lp(0,-.004,-.085),Lp(-.020,-.045,-.080),Lp(-.030,-.075,-.030)],.018),.0048,BLACK,6)
    if i>3:
        prof('FLW_Smoke_Block_%d'%i,fx+x-.06,fx+x+.06,[(fy+.05,2.12),(fy+.20,2.06),(fy+.25,2.13),(fy+.16,2.23),(fy+.05,2.20)],GREEN,.008)
        for k,(yy_,zz_) in enumerate(((.075,2.140),(.075,2.185),(.185,2.095),(.165,2.200))): [screw('FLW_Smoke_Block_Screw_%d_%d_%d'%(i,k,s+1),(fx+x+s*.060,fy+yy_,zz_),(s,0,0),.005) for s in(-1,1)]
prof('FLW_Smoke_Bar',fx-.37,fx+.37,[(fy+.16,1.955),(fy+.235,1.955),(fy+.265,1.985),(fy+.20,2.035),(fy+.16,2.035)],GREEN,.006)
_n2=set(O)-_e2
fyaw=pivot('Pivot_FLW_Yaw',(fx,fy,TT)); fel=pivot('Pivot_FLW_Elevation',(fx,FY,FZ),fyaw,'X',(-12,40)); fmt=pivot('Mount_FLW',(fx,fy-.25,FG-(GZ-2.085)),fel); fmt.lock_rotation=(True,)*3
fh=pivot('Pivot_FLW_Hatch',(tx,ty-.200-.205-.035,TT-.004+.085),axis='X',lim=(0,100))
grp={}
for o in _n2:
    if o.type!='MESH': continue
    n=o.name; k=fh if n.startswith(('FLW_Hatch_Lid','FLW_Hatch_Hinge','FLW_Hatch_Grip')) else None if n.startswith(('FLW_Roof','FLW_Hatch','FLW_Base')) or (n.startswith('Bolt_FLW_') and n[9:].isdigit()) else fel if n.startswith(('FLW_Sight','FLW_Lens','FLW_Cradle','FLW_Axle','Bolt_FLW_S')) else fyaw
    if n.startswith('Bolt_'): o.name='FLW_'+n; n=o.name
    if k: grp.setdefault(k,[]).append(n)
for k,v in grp.items(): attach(k,*v)
for i,(x,y,z,yaw_) in enumerate(FT):
    q=Mx.Rotation(math.radians(-yaw_),4,'Z')@Mx.Rotation(math.radians(-48),4,'X'); e=point('FLW_Muzzle_Smoke_%d'%i,(0,0,0),fyaw); e.matrix_world=Mx.Translation(Vector((fx+x,fy+y,z))+q@Vector((0,0,.24)))@q
point('FLW_Camera',(sxw,sy1+.03,sz0+.180),fel,L90)

# ---- bow guard ----
def arm(s): return [(2.09,1.315),(2.80,1.150),(2.875,1.115),(2.915,1.03),(2.905,.72),(2.86,.62),(2.80,.62),(2.835,.74),(2.850,1.00),(2.80,1.075),(2.09,1.255)]
for s,t in((-1,'L'),(1,'R')):
    a_,b_=sorted((s*.395,s*.430)); prof('A2_Guard_Arm_'+t,a_,b_,arm(s),GREEN,.004)
    box('A2_Guard_Pad_'+t,(s*.412,2.925,.965),(.052,.030,.17),BLACK,.006,rot=(math.radians(3),0,0)); box('A2_Guard_Block_'+t,(s*.475,2.845,.80),(.075,.085,.30),GREEN,.010,rot=(math.radians(-7),0,0))
    tube('A2_Guard_Foot_'+t,[(s*.412,2.82,.655),(s*.412,2.70,.685)],.020,GREEN,10)
    # IR light: louvred box between arm and headlight
    box('A2_IR_Box_'+t,(s*.525,2.800,1.020),(.115,.075,.120),GREEN,.006); box('A2_IR_Glass_'+t,(s*.525,2.840,1.020),(.088,.006,.092),LENS,.002)
    for i in range(3): box('A2_IR_Bar_%s_%d'%(t,i),(s*.525,2.845,.992+.028*i),(.092,.006,.006),DARK,.001)
    top=[(s*.43,2.80,1.125),(s*.62,2.775,1.125),(s*1.00,2.585,1.165),(s*1.205,2.17,1.245)]; low=[(s*1.205,2.17,.875),(s*1.00,2.575,.835),(s*.62,2.775,.835),(s*.43,2.83,.835)]
    tube('A2_Cage_Frame_'+t,fillet(top+low,.06),.019,GREEN,10); tube('A2_Cage_Low_'+t,fillet([(s*1.205,2.17,.945),(s*1.00,2.575,.905),(s*.62,2.775,.905),(s*.43,2.83,.905)],.06),.016,GREEN,8)
    tube('A2_Cage_Top_'+t,fillet([(s*.43,2.28,1.280),(s*.95,2.26,1.262),(s*1.195,2.19,1.248)],.05),.017,GREEN,8); tube('A2_Cage_Top2_'+t,[(s*.72,2.27,1.270),(s*.80,2.688,1.142)],.014,GREEN,8)
    for i,(x,y,z0,z1) in enumerate(((1.105,2.375,.855,1.205),(.62,2.772,.835,1.125))): tube('A2_Cage_Post_%s_%d'%(t,i),[(s*x,y,z0),(s*x,y,z1)],.016,GREEN,8)
P0,P1=Vector((0,2.10,1.302)),Vector((0,2.83,1.128)); u_=(P1-P0).normalized(); n_=X.cross(u_).normalized(); n_=n_ if n_.z>0 else -n_
mesh('A2_Guard_Plate',[Vector((x,0,0))+p+n_*h for h in(0,.010) for x,p in((-.395,P0),(.395,P0),(.395,P1),(-.395,P1))],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],GREEN,bevel=.002)
_v=[];_f=[]
for r in range(6):
    for c in range(8 if r%2 else 7):
        p=P0+u_*(.12+.088*r)+n_*.0112+X*((c-(3.5 if r%2 else 3))*.092); k=len(_v); _v+=[p+(X*math.cos(math.pi*a/5)+u_*math.sin(math.pi*a/5))*.022 for a in range(10)]; _f.append(tuple(range(k,k+10)))
mesh('A2_Guard_Holes',_v,_f,BLACK); 
for p_ in O['A2_Guard_Holes'].data.polygons:
    if p_.normal.z<0: p_.flip()
tube('A2_Guard_Tube_Front',[(-.43,2.850,1.105),(.43,2.850,1.105)],.042,GREEN,16); tube('A2_Guard_Tube_Rear',[(-.43,2.095,1.300),(.43,2.095,1.300)],.022,GREEN,10); box('A2_Guard_Beam',(0,2.862,.862),(.80,.030,.050),GREEN,.005)
# ---- rear: camera housing, two jammer units, satellite dome ----
prof('A2_Cam_Housing',-.095,.195,[(-2.575,1.560),(-2.575,1.665),(-2.52,1.725),(-2.36,1.725),(-2.32,1.68),(-2.32,1.560)],BLACK,.010); prof('A2_Cam_Hood',-.105,.205,[(-2.640,1.675),(-2.560,1.735),(-2.36,1.735),(-2.36,1.727),(-2.555,1.727),(-2.632,1.670)],BLACK,.002)
for i in(0,1): box('A2_Cam_Hinge_%d'%i,(-.02+.14*i,-2.605,1.690),(.045,.035,.028),BLACK,.004)
lathe('A2_Cam_Ball',[(0,.052),(.020,.048),(.036,.034),(.042,.012),(.042,-.02)],'y',(-.030,-2.575,1.610),DARK,20,rot=(0,0,math.pi)); cyl('A2_Cam_Lens',.019,.004,'y',(-.030,-2.627,1.610),LENS,18)
lathe('A2_Cam_IR_Ring',[(.028,0),(.034,0),(.034,.008),(.028,.008)],'y',(.075,-2.584,1.615),RED,20,caps=False); cyl('A2_Cam_IR',.028,.006,'y',(.075,-2.577,1.615),LENS,18); cyl('A2_Cam_Plug',.017,.020,'y',(.150,-2.584,1.600),DARK,14)
for s,t in((-1,'L'),(1,'R')):
    c_=s*.70; box('A2_Jammer_'+t,(c_,-2.735,1.580),(.47,.235,.235),BLACK,.014)
    for i in range(9): box('A2_Jammer_Rib_%s_%d'%(t,i),(c_-.18+.045*i,-2.7,1.702),(.010,.16,.012),BLACK,.002)
    box('A2_Jammer_Tray_'+t,(c_,-2.715,1.456),(.50,.24,.012),GREEN,.003)
    for i in(-1,1): box('A2_Jammer_Clip_%s_%d'%(t,i+1),(c_+i*.17,-2.857,1.60),(.030,.012,.16),DARK,.003)
box('A2_Jammer_Label',(-.78,-2.8545,1.585),(.10,.002,.10),bpy.data.materials.get('Light_Green') or WHITE,0)
DX,DY,DZ=.66,-2.29,1.715
lathe('A2_Dome',[(0,0),(.225,0),(.243,.014),(.243,.030),(.236,.052),(.215,.078),(.165,.098),(.09,.107),(0,.110)],'z',(DX,DY,DZ),DOME,40)
for i in range(8): a_=math.pi*i/4+.2; box('A2_Dome_Lug_%d'%i,(DX+.247*math.cos(a_),DY+.247*math.sin(a_),DZ+.012),(.024,.024,.022),DOME,.004,rot=(0,0,a_))
for i in range(4): a_=math.pi*i/2+.785; cyl('A2_Dome_Leg_%d'%i,.012,.13,'z',(DX+.20*math.cos(a_),DY+.20*math.sin(a_),DZ-.065),GREEN,8)
lathe('A2_Dome_Ring',[(.19,-.012),(.235,-.012),(.235,0),(.19,0)],'z',(DX,DY,DZ),GREEN,32,caps=False)
point('A2_Camera_Rear',(-.030,-2.635,1.610),rot=(math.radians(90),0,0))
bpy.context.view_layer.update()
for o in set(O)-_e2:
    if o.type=='MESH': col.objects.unlink(o); A2C.objects.link(o)
