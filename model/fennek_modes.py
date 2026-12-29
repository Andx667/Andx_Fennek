"""Show one version of the vehicle in fennek_functional.blend."""
import bpy
A1=('WS_','Bolt_WS','Hatch_Lid_Gunner','Hatch_Hinge_Gunner','Hatch_Grip_Gunner','Hatch_Ring_Gunner','Hatch_Spring_Gunner','Smoke_','Barrel_Rest','Rear_Camera')
MAST=('Mast_Box','Mast_Neck','Mast_Flap','Mast_Bearing','Mast_Tube_Inner')      # rises with the mast; the Pionier has none
HEAD=('Sensor_','Lens_')
GUNS=('GMW_','MG3_','M2_','MG5_')
OUT={'A1':('FLW_','A2_','JF_','PI_','BAA2_'),'A2':A1+('JF_','PI_','BAA2_'),'JFST':('FLW_','A2_','PI_','Rear_Camera')+HEAD,
     'PI':('FLW_','A2_','JF_','BAA2_')+MAST+HEAD,'PIA2':A1+('JF_','BAA2_')+MAST+HEAD}      # parts each version does without
def flw(role): return role in('A2','PIA2')
def show(role='A1',weapon='GMW'):
    O=bpy.data.objects; bpy.context.view_layer.update()
    if flw(role): m=O['Mount_Weapon']; w=O['Mount_FLW'].matrix_world.copy(); m.parent=O['Pivot_FLW_Elevation']; m.matrix_parent_inverse.identity(); bpy.context.view_layer.update(); m.matrix_world=w
    gone=OUT[role]+('Cover_',)+tuple(g for g in GUNS if g!=weapon+'_')
    for o in O:
        if o.type!='MESH' or not o.users_collection: continue
        h=o.name.startswith(gone) or 'coarse' in o      # shown as seen from close up
        if h or o.name.startswith(GUNS+('FLW_','A2_','JF_','PI_','BAA2_')): o.hide_set(h); o.hide_render=h
    bpy.context.view_layer.update()
def a2(weapon='M2'): show('A2',weapon)
