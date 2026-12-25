"""One fixed console per rear seat: sensor screen, camera panel and stick for the observer (left), map screen and keypad for the commander (right).
The real vehicle has a single sliding console with both halves side by side ("Schiebekonsole", bundeswehr.de; photo 04). In the game only the observer aims the sensor,
so each seat gets the half it needs. Executed after fennek_interior_detail.py, which builds the two halves next to each other."""
CX=.46                                                      # the seats are at -CX and +CX
MAPS=('Console_Computer','Screen_Map_View','Console_Key_','Console_Keypad','Console_Dial','Console_Cord','CDet_Bracket_A','CDet_Bolt_A','CDet_Rail_A','CDet_Plug_A','CDet_Label_A','CDet_Lead_A','CDet_Key_','CDet_KeyS_')
SENS=('Console_Monitor','Screen_Thermal_View','Console_IR_Panel','Console_Knob_','Console_Stick','CDet_Bracket_M','CDet_Bolt_M','CDet_Rail_M','CDet_MonPlug_','CDet_KeyI_')
GONE_=('Console_Rail_','Console_Carriage','Console_Hanger','Console_Arm','Console_Cable_0','CDet_MonLead_')
_all=[o for o in O if o.type=='MESH' and (o.name.startswith(('Console_','CDet_')) or o.name in('Screen_Map_View','Screen_Thermal_View'))]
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
