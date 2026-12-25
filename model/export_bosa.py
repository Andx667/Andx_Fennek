"""Exports the BoSA station: Fennek_BoSA (set up) and Fennek_BoSA_Packed (folded, for carrying), and adds both to export/manifest.json.
Run: blender -b fennek_bosa.blend -P export_bosa.py"""
import bpy,bmesh,os,math,json
from mathutils import Matrix,Vector
H=os.path.dirname(os.path.abspath(__file__)); X=os.path.join(H,'export'); O=bpy.data.objects; sc=bpy.context.scene
M=bpy.data.materials.new('Gun_BoSA'); GM=bpy.data.materials.new('metal_1mm_BF7032579F3C450F'); SRC=[o for o in O if o.type=='MESH' and o.name.startswith('BoSA_')]
HOUSE=('BoSA_A_','BoSA_B_','BoSA_C_'); man={}
def hull(name,objs,C):
    b=bmesh.new()
    for o in objs: me=o.data.copy(); me.transform(o.matrix_world); b.from_mesh(me)
    v=[q.co.copy() for q in b.verts]; b.free(); b=bmesh.new(); [b.verts.new(q) for q in v]; bmesh.ops.remove_doubles(b,verts=b.verts,dist=.008); r=bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=list({g for g in r['geom_interior']+r['geom_unused'] if isinstance(g,bmesh.types.BMVert)}),context='VERTS'); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(GM); o=O.new(name,me); C.objects.link(o); o['usage']='FireGeo'; return o
def export(name,objs):
    C=bpy.data.collections.new(name); sc.collection.children.link(C); bpy.context.view_layer.update(); e=man[name]={'meshes':{},'colliders':{},'materials':['Gun_BoSA'],'points':{},'bones':{}}
    for k,(ratio,drop) in enumerate(((1,0),(.5,.012),(.2,.035),(.10,.07))):
        b=bmesh.new()
        for o in objs:
            if o.dimensions.length<drop: continue
            me=o.data.copy(); me.transform(o.matrix_world); b.from_mesh(me)
        bmesh.ops.triangulate(b,faces=b.faces); me=bpy.data.meshes.new('%s_LOD%d'%(name,k)); b.to_mesh(me); b.free(); me.materials.append(M); n=O.new(me.name,me); C.objects.link(n)
        for p in me.polygons: p.material_index=0
        bpy.ops.object.select_all(action='DESELECT'); n.select_set(True); bpy.context.view_layer.objects.active=n
        if ratio<1: m=n.modifiers.new('d','DECIMATE'); m.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
        b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_area()<1e-8],context='FACES'); b.to_mesh(me); b.free()
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); m=n.modifiers.new('wn','WEIGHTED_NORMAL'); m.keep_sharp=True; bpy.ops.object.modifier_apply(modifier='wn')
        c=[v.co for v in me.vertices]; e['meshes'][n.name]={'tris':len(me.polygons),'min':[round(min(v[i] for v in c),3) for i in range(3)],'max':[round(max(v[i] for v in c),3) for i in range(3)]}; print('LOD',n.name,len(me.polygons))
    return C,e
def save(C,e):
    for o in C.objects:
        if o.name.startswith('UCX'): e['colliders'][o.name]={'usage':'FireGeo','materials':[GM.name]}
        elif o.type=='EMPTY': e['points'][o.name]=[round(v,4) for v in o.location]
    f=os.path.join(X,C.name+'.fbx'); bpy.context.view_layer.update(); bpy.ops.export_scene.fbx(filepath=f,collection=C.name,global_scale=1.0,check_existing=False,use_selection=False,object_types={'MESH','OTHER','EMPTY','ARMATURE'},use_custom_props=True,add_leaf_bones=False,bake_anim=False)
    u=os.path.basename(os.path.expanduser('~')).encode(); d=open(f,'rb').read(); open(f,'wb').write(d.replace(b'Users\\'+u,b'Users\\'+b'x'*len(u)).replace(b'Users/'+u,b'Users/'+b'x'*len(u))); print('FBX',C.name,round(os.path.getsize(f)/1e6,2),'MB')
    for o in list(C.objects):
        if not o.name.startswith(C.name): O.remove(o)
part=lambda *p:[o for o in SRC if o.name.startswith(p)]
C,e=export('Fennek_BoSA',SRC)
for t in 'ABC': hull('UCX_FG_'+t,part('BoSA_%s_Body'%t,'BoSA_%s_Lid'%t),C)
hull('UCX_FG_Head',part('BoSA_I_Head','BoSA_I_Hood','BoSA_I_Low'),C); hull('UCX_FG_Pole',part('BoSA_I_Pole'),C)
save(C,e)
O['BoSA_LEFT'].rotation_euler=O['BoSA_RIGHT'].rotation_euler=(0,0,math.pi); bpy.context.view_layer.update()
C,e=export('Fennek_BoSA_Packed',part(*HOUSE)); hull('UCX_FG_Box',part('BoSA_A_Body','BoSA_A_Lid','BoSA_B_Body','BoSA_B_Lid','BoSA_C_Body','BoSA_C_Lid'),C); save(C,e)
F=os.path.join(X,'manifest.json'); d=json.load(open(F)); d.update(man); json.dump(d,open(F,'w'),indent=1); print('BOSA EXPORTED')
