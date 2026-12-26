"""Puts the exported textures on the Blender materials; used by the render scripts."""
import bpy,os
T=os.path.join(os.environ.get('HQ_EXPORT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'export'),'Textures')
TEX={'Wreck_Burnt':('Fennek_Wreck_BCR',None,0),'Vehicle_Parts':('Fennek_Parts_BCR',None,0),'Vehicle_Parts_Int':('Fennek_Parts_BCR',None,0),'Interior_Panels':('Fennek_Interior_Panels_BCR','Fennek_Interior_Panels_EM',1.2),'Screen_Rear':(None,'Fennek_Screen_Rear_EM',1.3),'Screen_Thermal':(None,'Fennek_Screen_Thermal_EM',1.3),'Screen_Weapon':(None,'Fennek_Screen_Weapon_EM',1.0),'Markings':('Fennek_Markings_BCA',None,0),'Number_Plate':('Fennek_Plate_BCR',None,0),'Camo_Cover':('Fennek_Cover_BCA',None,0)}
SIGNS={'Sign_Symbol':'Symbol_Recon','Sign_Echelon':'Echelon_Company','Sign_Left1':'Sign_Blank','Sign_Left2':'Sign_4','Sign_Right1':'Sign_L','Sign_Right2':'Sign_3','Sign_Right3':'Sign_Blank'}; SIGNS.update({'Plate_Digit%d'%i:'Plate_%d'%i for i in range(1,7)})      # what the changeable signs show in the pictures
TEX.update({'Gun_'+g:('Fennek_Gun_%s_BCR'%g,None,0) for g in ('M2','MG3','MG5','GMW','BoSA')}); TEX.update({k:('Fennek_Parts_BCR',None,0) for k in ('Vehicle_Parts_Clean','Vehicle_Lens')})
TEX.update({k:('Signs/'+v+'_BCA',None,0) for k,v in SIGNS.items()})
def img(n,cs='sRGB'): i=bpy.data.images.load(os.path.join(T,n+'.tif'),check_existing=True); i.colorspace_settings.name=cs; i.alpha_mode='CHANNEL_PACKED'; return i
def dress():
    for m in bpy.data.materials:
        t=TEX.get(m.name.split('.')[0])
        if not t: continue
        m.use_nodes=True; N=m.node_tree; p=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED')
        if t[0] and os.path.exists(os.path.join(T,t[0]+'.tif')):
            i=N.nodes.new('ShaderNodeTexImage'); i.image=img(t[0]); N.links.new(i.outputs[0],p.inputs['Base Color']); N.links.new(i.outputs[1],p.inputs['Alpha' if t[0].endswith('BCA') else 'Roughness'])
        if t[1]: i=N.nodes.new('ShaderNodeTexImage'); i.image=img(t[1]); N.links.new(i.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=t[2]
