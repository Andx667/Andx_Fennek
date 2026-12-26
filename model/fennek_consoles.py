"""One fixed console per rear seat: sensor screen, camera panel and stick for the observer (left), weapon sight screen, keypad and handle for the commander (right), who aims the weapon station.
The real vehicle has a single sliding console with both halves side by side ("Schiebekonsole", bundeswehr.de; photo 04). In the game only the observer aims the sensor,
so each seat gets the half it needs. Executed after fennek_interior_detail.py, which builds the two halves next to each other."""
CX=.46                                                      # the seats are at -CX and +CX
MAPS=('Console_Computer','Screen_Weapon_View','Console_Key_','Console_Keypad','Console_Dial','Console_Cord','CDet_Bracket_A','CDet_Bolt_A','CDet_Rail_A','CDet_Plug_A','CDet_Label_A','CDet_Lead_A','CDet_Key_','CDet_KeyS_')
SENS=('Console_Monitor','Screen_Thermal_View','Console_IR_Panel','Console_Knob_','Console_Stick','CDet_Bracket_M','CDet_Bolt_M','CDet_Rail_M','CDet_MonPlug_','CDet_KeyI_')
GONE_=('Console_Rail_','Console_Carriage','Console_Hanger','Console_Arm','Console_Cable_0','CDet_MonLead_')
_all=[o for o in O if o.type=='MESH' and (o.name.startswith(('Console_','CDet_')) or o.name in('Screen_Weapon_View','Screen_Thermal_View'))]
_left=[o.name for o in _all if not o.name.startswith(MAPS+SENS+GONE_)]; assert not _left,_left
for o in [o for o in _all if o.name.startswith(GONE_)]: O.remove(o)
con.constraints.clear(); con.lock_location=(True,)*3; bpy.context.view_layer.update()
def move(pre,x0,yaw,x1):
    """the halves were turned 6 degrees towards the middle: turn them straight and set them in front of their seat"""
    T=Matrix.Translation((x1,.40,0))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation((-x0,-.40,0)); L=[o for o in O if o.type=='MESH' and o.name.startswith(pre)]
    for o in L: w=T@o.matrix_world; o.parent=root; o.matrix_parent_inverse=Matrix(); o.matrix_world=w
    return L
move(MAPS,-.170,-6,CX); _s=move(SENS,.165,6,-CX)
# roof bracket, arm behind the housings, one cable each
for t,x in(('L',-CX),('R',CX)):
    r=roof(x,.575); box('Console_Mount_'+t,(x,.575,r.z-.007),(.15,.09,.014),IGREEN,.004)
    for i in(-1,1): cyl('Console_MountBolt_%s%d'%(t,i+1),.008,.008,'z',(x+i*.055,.575,r.z-.017),STEEL,6)
    tube('Console_Post_'+t,fillet([(x,.575,r.z-.010),(x,.575,1.20),(x,.40 if x>0 else .43,1.15 if x>0 else 1.19)],.05),.017,IGREEN,10); box('Console_Clamp_'+t,(x,.535,1.40),(.10,.075,.09),IGREEN,.008)
    tube('Console_Lead_'+t,fillet([(x-.09,.47,1.46),(x-.09,.545,1.50),(x-.05,.575,1.56),(x-.04,.585,r.z-.012)],.03),.008,BLACK,7)
tube('Console_StickArm_L',fillet([(-CX,.500,1.185),(-CX,.500,1.030),(-CX,.310,1.030)],.04),.012,IGREEN,8)
bpy.context.view_layer.update(); con.matrix_world=Matrix.Translation((-CX,.42,1.62)); bpy.context.view_layer.update()
attach(con,*[o.name for o in _s],*('Console_%s_L'%k for k in('Mount','Post','Clamp','Lead','StickArm')),'Console_MountBolt_L0','Console_MountBolt_L2')
point('Console_Commander',(CX,.37,1.37))
# handle of the weapon station, right of the commander's keypad
_hx,_hy,_hz=CX+.215,.315,1.085
tube('Console_HandleArm',fillet([(CX+.05,.560,1.150),(CX+.215,.500,1.120),(CX+.215,.330,1.050)],.04),.012,IGREEN,8); box('Console_Handle_Base',(_hx,_hy,_hz-.022),(.085,.095,.040),BLACK,.010)
lathe('Console_Handle_Boot',[(.030,0),(.026,.010),(.029,.016),(.021,.026),(.023,.032),(.014,.042)],'z',(_hx,_hy,_hz-.002),BLACK,14); tube('Console_Handle_Grip',[(_hx,_hy,_hz+.030),(_hx,_hy-.006,_hz+.080),(_hx,_hy-.016,_hz+.125)],.0165,BLACK,12)
box('Console_Handle_Head',(_hx,_hy-.018,_hz+.134),(.040,.044,.026),BLACK,.008); box('Console_Handle_Trigger',(_hx,_hy+.010,_hz+.098),(.010,.014,.030),DARK,.003); lcyl('Console_Handle_Button',frame((_hx-.008,_hy-.020,_hz+.149)),(0,0,0),.0060,.006,RED,10,'z'); lcyl('Console_Handle_Hat',frame((_hx+.009,_hy-.022,_hz+.150)),(0,0,0),.0065,.008,DARK,8,'z')
# second screen of the commander: map of the Bundeswehr Mod's battle management system, on an arm beside the sensor monitor and turned towards the seat. The picture is an own small model (Screen_BMS_View)
_bM=frame((-.135,.375,1.415),-6,-30); _bw,_bh=.220,.174
lbox('Console_BMS_Housing',_bM,(0,.026,0),(_bw+.050,.045,_bh+.056),BLACK,.010); lbox('Console_BMS_Back',_bM,(0,.058,.004),(_bw-.030,.024,_bh-.040),DARK,.006)
quad('Console_BMS_Glass',_bM,_bw+.008,_bh+.008,SCREEN,off=-.0025); quad('Screen_BMS_View',_bM,_bw,_bh,S_BMS,(18/1024,1-903/1024,1006/1024,1-121/1024),off=-.0015)
for i in(-1,1):
    lbox('Console_BMS_Rim_H%d'%(i+1),_bM,(0,-.001,i*(_bh/2+.013)),(_bw+.046,.012,.016),BLACK,.003); lbox('Console_BMS_Rim_V%d'%(i+1),_bM,(i*(_bw/2+.013),-.001,0),(.016,.012,_bh+.014),BLACK,.003)
for i in range(6): lbox('Console_BMS_Key_%d'%i,_bM,(-.0875+.035*i,-.009,-_bh/2-.013),(.020,.006,.009),DARK if i else RED,.002)
for i in range(5): lbox('Console_BMS_Fin_%d'%i,_bM,(-.064+.032*i,.073,.004),(.005,.012,_bh-.060),DARK,.001)
_bb=_bM@Vector((0,.078,.004)); box('Console_BMS_Clamp',(-CX,.575,1.44),(.052,.052,.050),IGREEN,.008); lcyl('Console_BMS_Joint',_bM,(0,.080,.004),.024,.020,STEEL,14)
tube('Console_BMS_Arm',fillet([(-CX,.575,1.44),(-.20,.575,1.44),tuple(_bb)],.05),.013,IGREEN,10)
tube('Console_BMS_Lead',fillet([tuple(_bM@Vector((-.070,.066,-.055))),tuple(_bM@Vector((-.070,.115,-.060))),(-.30,.590,1.425),(-CX+.034,.590,1.47),(-CX+.030,.592,1.60)],.03),.006,BLACK,7)
