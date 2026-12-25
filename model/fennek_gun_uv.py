"""Unwraps every gun onto one sheet of its own; bake_guns.py and make_gun_textures.py fill it. Executed at the end of build_fennek_functional.py."""
bpy.context.view_layer.update(); _dg=bpy.context.evaluated_depsgraph_get()
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for _g in('M2_','MG3_','MG5_','GMW_'):
    G_=[o for o in O if o.type=='MESH' and o.name.startswith(_g)]; bpy.ops.object.select_all(action='DESELECT')
    for o in G_:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(_dg),preserve_all_data_layers=False,depsgraph=_dg); o.modifiers.clear(); o.data=me; me.name=o.name
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UVMap'); o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=G_[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0015)
    bpy.ops.object.mode_set(mode='OBJECT'); print('GUN UV',_g,len(G_))
