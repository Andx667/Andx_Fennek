"""Workbench renders of the blockout from the main angles."""
import bpy,math,os
from mathutils import Vector
sc=bpy.context.scene; H=os.path.dirname(bpy.data.filepath)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_shadows=True
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=1.3
w=bpy.data.worlds.new('w'); w.color=(.35,.38,.42); sc.world=w
sc.render.resolution_x,sc.render.resolution_y=1280,853
for n,p,t,l in(('side',(-16,2.2,1.7),(0,.1,1.05),92),('front',(0,13,1.6),(0,0,1.15),110),('rear',(1.2,-12,1.8),(0,0,1.15),105),('q22',(-7.5,8.5,2.1),(0,.1,1.05),60),('top07',(-6,2.5,7.5),(0,0,.9),62)):
    c=bpy.data.objects.new(n,bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location=p; c.data.lens=l
    c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=c; sc.render.filepath=os.path.join(H,'renders',n+'.png'); bpy.ops.render.render(write_still=True)
