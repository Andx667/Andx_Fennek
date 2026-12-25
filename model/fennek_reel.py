"""Cable reel on the fold-down rear flap (photo 35), tripod and cable for the sensor set up away from the vehicle, changeable tactical sign and plate digits.
Runs inside build_fennek_functional.py after the interior and before the timeline demo; the compartment is cut there."""
RG=bpy.data.materials['Interior_Green']; HZ=.575; RX=-.77                                  # hinge height, middle of the reel
_h0=rp(RX,HZ,.004); flap=pivot('Pivot_Reel_Flap',_h0,axis='X',lim=(0,85))
RC=rp(RX,.723,-.165); _i=(math.atan(TAN),0,0)
# frame of a flap-aligned box: s along the flap from the hinge, h inwards
def fbox(name,x,s,h,size,m,bev=.003): return box(name,rp(x,HZ+s*.8957,-h),size,m,bev,rot=_i)
rpoly('Reel_Flap_Inner',[(-1.02,.60),(-.52,.60),(-.52,.925),(-1.02,.925)],RG,-.014,-.010,.002)
for i in(-1,1):
    x=RX+i*.200; k=[rp(x,HZ+.165*.8957+d,-.018) for d in(-.075,.075)]
    tube('Reel_Arm_%d'%(i+1),[k[0],RC+Vector((i*.200,0,0)),k[1]],.012,RG,6); cyl('Reel_Hub_%d'%(i+1),.026,.05,'x',(RC.x+i*.195,RC.y,RC.z),DARK,14)
    lathe('Reel_Flange_%d'%(i+1),[(.116,-.004),(.145,-.004),(.145,.004),(.116,.004),(.116,-.004)],'x',(RC.x+i*.160,RC.y,RC.z),RG,32,caps=False); lathe('Reel_Disc_%d'%(i+1),[(0,-.003),(.088,-.003),(.088,.003),(0,.003)],'x',(RC.x+i*.160,RC.y,RC.z),RG,24)
    for q in range(8):                                     # the slots in the flange are the gaps between these webs
        a=q*math.pi/4; o=box('Reel_Web_%d_%d'%(i+1,q),(RC.x+i*.160,RC.y+.102*math.cos(a),RC.z+.102*math.sin(a)),(.006,.034,.030),RG,0,rot=(a,0,0))
_p=[(.03,-.150)]; w=.300/15
for q in range(15): _p+=[(.108,-.150+w*q+.002),(.117,-.150+w*(q+.5)),(.108,-.150+w*(q+1)-.002)]
lathe('Reel_Cable_Coil',_p+[(.03,.150)],'x',tuple(RC),BLACK,28)
tube('Reel_Crank',[(RC.x-.215,RC.y,RC.z),(RC.x-.235,RC.y,RC.z),(RC.x-.235,RC.y-.02,RC.z-.085)],.007,DARK,6); cyl('Reel_Crank_Grip',.013,.05,'x',(RC.x-.215,RC.y-.02,RC.z-.085),ORANGE,12)
tube('Reel_Cable_End',[RC+Vector((.09,-.02,.112)),RC+Vector((.11,-.07,.10)),RC+Vector((.12,-.115,.045)),RC+Vector((.12,-.120,.0))],.008,BLACK,6); cyl('Reel_Plug',.016,.05,'z',tuple(RC+Vector((.12,-.120,-.02))),DARK,12)
for s in(-.96,-.56): fbox('Reel_Flap_Latch_%d'%(-s*100),s,.375,.022,(.05,.02,.03),DARK)
tube('Reel_Seal',[rp(x,z,-.004) for x,z in((-1.055,.582),(-.485,.582),(-.485,.945),(-1.055,.945))],.006,BLACK,6,closed=True)
for i in(-1,1): cyl('Reel_Flap_Hinge_%d'%(i+1),.011,.09,'x',tuple(rp(RX+i*.19,HZ-.006,.012)),GREEN,10)
attach(flap,'Rear_Panel_Left','Plate_Rear','Plate_Rear_Holder','Plate_Lamp_*',*('Reel_'+n for n in('Flap_Inner','Arm_*','Hub_*','Flange_*','Disc_*','Web_*','Cable_*','Crank*','Plug','Flap_Latch_*')))
point('Reel_Plug',tuple(RC+Vector((.12,-.12,-.04))),flap)

# ---- tripod: the sensor is taken off the mast and set up to 40 m away; stands beside the vehicle in this file ----
TP=Vector((-3.4,-2.4,0)); TH=1.05
def tb(n,pts,r,m,k=10): return tube('Tripod_'+n,[TP+Vector(p) for p in pts],r,m,k)
for q in range(3):
    a=math.radians(90+120*q); c,s=math.cos(a),math.sin(a); f=lambda t:(c*(.06+.44*t),s*(.06+.44*t),(TH-.13)*(1-t)+.02*t)
    tb('Leg_%d'%q,[f(0),f(.56)],.019,RG); tb('LegLow_%d'%q,[f(.50),f(.97)],.013,DARK,8); tb('Clamp_%d'%q,[f(.53),f(.58)],.025,DARK); tb('Foot_%d'%q,[f(.95),f(1)],.022,BLACK); tb('Brace_%d'%q,[f(.42),(c*.03,s*.03,.52)],.007,DARK,6)
_z=lambda n,p,m,k=24: lathe('Tripod_'+n,p,'z',tuple(TP),m,k)
_z('Column',[(0,.46),(.022,.46),(.022,TH-.12),(0,TH-.12)],DARK,16); _z('Head',[(0,TH-.16),(.075,TH-.16),(.085,TH-.13),(.085,TH-.07),(.06,TH-.05),(.095,TH-.03),(.095,TH),(0,TH)],RG)
box('Tripod_Connector',tuple(TP+Vector((0,-.115,TH-.10))),(.10,.07,.075),RG,.005); cyl('Tripod_Plug',.017,.05,'z',tuple(TP+Vector((0,-.125,TH-.16))),DARK,12)
tb('Cable',[(0,-.125,TH-.18),(0,-.135,.55),(.02,-.15,.12),(.03,-.22,.010),(.03,-.40,.008)],.008,BLACK,6)
trip=pivot('Pivot_Tripod',TP); slot=pivot('Mount_Tripod_Sensor',TP+Vector((0,0,TH)),trip); attach(trip,'Tripod_*'); point('Tripod_Cable',tuple(TP+Vector((.03,-.40,0))),trip)
# one metre of cable on the ground; the script lays up to 40 of them end to end
CS=pivot('Pivot_CableSeg',TP+Vector((0,-1.6,0))); o=tube('CableSeg_1m',[TP+Vector((x,-1.6+y,.008)) for x,y in((0,0),(.012,.2),(-.018,.4),(.015,.62),(-.010,.82),(0,1))],.008,BLACK,5); attach(CS,'CableSeg_*')

# winch hook as a separate object: hangs on the end of the cable, origin where the cable ends
HP=TP+Vector((0,-3.0,.05)); hv=lambda *p: tuple(HP+Vector(p)); HK=pivot('Pivot_WinchHook',HP)
lathe('WinchHook_Ferrule',[(0,-.03),(.013,-.03),(.015,.05),(0,.05)],'y',tuple(HP),STEEL,12); tube('WinchHook_Eye',[hv(0,.070+.024*math.cos(a*math.pi/6),.024*math.sin(a*math.pi/6)) for a in range(12)],.008,STEEL,6,closed=True)
tube('WinchHook_Hook',[hv(0,.095,0),hv(0,.125,0),hv(0,.150,-.018)]+[hv(0,.185+.040*math.cos(a),-.030+.045*math.sin(a)) for a in(math.radians(q) for q in(120,80,40,0,-40,-80,-120,-160,-190))],.013,DARK,8); tube('WinchHook_Latch',[hv(0,.150,-.012),hv(0,.150,-.028)],.006,STEEL,6)
attach(HK,'WinchHook_*')

# ---- signs whose characters can be swapped in the Workbench: every character is its own small surface with its own material ----
def signmat(n): return bpy.data.materials.get(n) or mat(n,(.6,.62,.62),.8)      # front and rear share one material
def surface_frame(o_,d_,up=Z):
    dg_=bpy.context.evaluated_depsgraph_get(); r=sc.ray_cast(dg_,Vector(o_),Vector(d_)); assert r[0]; n=r[2].normalized(); r0=up.cross(n).normalized(); return Matrix.Translation(r[1]+n*.0025)@Matrix((r0,-n,n.cross(r0))).transposed().to_4x4(),r[4].name
bpy.context.view_layer.update()
# "4 [/] L3": frame 180 x 130 mm, characters 60 mm (proportions from photo 12)
for tag,o_,d_ in(('Rear',(-.33,-5,1.415),(0,1,0)),('Front',(-.50,5,.945),(0,-1,0))):
    M,hit=surface_frame(o_,d_); print('SIGN',tag,'on',hit); q=lambda n,x,z,w,h: quad('Mark_Sign%s_%s'%(tag,n),M@Matrix.Translation((x,0,z)),w,h,signmat('Sign_'+n),(0,0,1,1))
    q('Symbol',0,0,.20,.15); q('Echelon',0,.0795,.10,.03)
    for i in range(2): q('Left%d'%(2-i),-.114-.040*i,-.035,.040,.064)
    for i in range(3): q('Right%d'%(i+1),.114+.040*i,-.035,.040,.064)
# six digits on both number plates
for tag,s in(('Rear',1),('Front',-1)):
    p=O['Plate_'+tag]; c=sum((p.matrix_world@v.co for v in p.data.vertices),Vector())/len(p.data.vertices); M,hit=surface_frame((c.x,c.y-s*1.5,c.z),(0,s,0)); assert hit=='Plate_'+tag,hit
    M=M@Matrix.Translation((c.x-M.translation.x if s>0 else M.translation.x-c.x,0,0)); W=max(v.co.x for v in p.data.vertices)-min(v.co.x for v in p.data.vertices)
    for i in range(6): quad('Mark_Plate%s_%d'%(tag,i+1),M@Matrix.Translation(((-.260+.171+.052*i+(.026 if i>2 else 0))*W/.52,-.0,0)),.052*W/.52,.084*W/.52,signmat('Plate_Digit%d'%(i+1)),(0,0,1,1))
attach(flap,'Mark_PlateRear_*')
