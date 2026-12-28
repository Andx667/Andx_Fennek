"""Quick look at the guns or the weapon stations. blender -b --factory-startup -P preview_guns.py -- M2|MG3|MG5|GMW out.png [cam x y z] [target x y z] [lens]"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]
exec(compile(open(os.path.join(H,'build_fennek_detail.py'),encoding='utf-8').read().split('# ---- hull ----')[0],'d','exec'))
_s=open(os.path.join(H,'build_fennek_detail.py'),encoding='utf-8').read(); exec(_s[_s.index('def prof('):].split('\n',2)[0]+'\n'+_s[_s.index('def prof('):].split('\n',2)[1])
import bmesh; O=bpy.data.objects
tx,ty,TT=.50,.14,1.805; GZ=2.165; y0=ty+.28; GUNSET=('M2','MG3','MG5','GMW'); STATION='1530' if 'WS' in A[0] else 'FLW'
exec(compile(open(os.path.join(H,'fennek_guns.py'),encoding='utf-8').read(),'fennek_guns.py','exec'))
if 'WS' in A[0]:                                           # 1530 with a gun, e.g. WS+GMW
    LENS=mat('Lens_Glass',(.02,.035,.04),.12); _w=A[0].split('+')[1]
    for o in list(O):
        if o.type=='MESH' and not o.name.startswith(_w+'_'): O.remove(o)
    _f=open(os.path.join(H,'build_fennek_functional.py'),encoding='utf-8').read(); _s0=_f[_f.index("tx,ty,TR,TT=.50"):_f.index("# sensor mast: everything")]; TR=.415; _h=H; from mathutils import Matrix
    exec('\n'.join(l for l in _s0.split('\n') if not l.startswith(('hatch(','_c=','_m=',"O['WS_Turntable']",'y0='))))
    A[0]=''; box('Ground',(tx,ty,1.76),(4,4,.02),BLACK,0)
if 'FLW' in A[0]:                                          # station with a gun on it, e.g. FLW+M2
    root=O['Fennek_ROOT']; PIV=PTS=col; _f=open(os.path.join(H,'build_fennek_functional.py'),encoding='utf-8').read(); exec(_f[_f.index('def pivot('):_f.index("for s,t in((-1,'L'),(1,'R')):",_f.index('def point('))])
    LENS=mat('Lens_Glass',(.02,.035,.04),.12); X=Vector((1,0,0)); L90=(math.radians(-90),0,0); g_=[o for o in O if o.type=='MESH' and not o.name.startswith(A[0].split('+')[1]+'_')]
    for o in g_: O.remove(o)
    _g=[o for o in O if o.type=='MESH']
    _a=open(os.path.join(H,'fennek_a2.py'),encoding='utf-8').read(); exec(compile(_a[:_a.index('# ---- bow guard ----')],'fennek_a2.py','exec'))
    for o in _g: o.location+=Vector((fx-tx,fy-.25-y0,FG-GZ))
    A[0]=''; box('Ground',(fx,fy,1.76),(4,4,.02),BLACK,0)
for o in O:
    if A[0] and o.type=='MESH' and not o.name.startswith(A[0]+'_'): o.hide_render=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for g in('M2','MG3','MG5','GMW','FLW','WS'):
    t=0; k=0
    for o in O:
        if o.type=='MESH' and o.name.startswith(g+'_'): me=o.evaluated_get(dg).data; me.calc_loop_triangles(); t+=len(me.loop_triangles); k+=1
    print('TRIS',g,k,t)
v=[float(x) for x in A[2:]]; c=Vector(v[:3] or (-.75,1.65,2.75)); t=Vector(v[3:6] or (.5,.78,2.15))
cam=O.new('c',bpy.data.cameras.new('c')); col.objects.link(cam); cam.location=c; cam.rotation_euler=(t-c).to_track_quat('-Z','Y').to_euler(); cam.data.lens=v[6] if len(v)>6 else 45; sc=bpy.context.scene; sc.camera=cam
for n,e,r in(('s',3.2,(50,0,200)),('f',1.0,(60,0,60))): l=O.new(n,bpy.data.lights.new(n,'SUN')); l.data.energy=e; l.data.angle=.1; l.rotation_euler=[math.radians(q) for q in r]; col.objects.link(l)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24; sc.eevee.use_raytracing=True; sc.render.resolution_x=1200; sc.render.resolution_y=680; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.6
sc.render.filepath=os.path.abspath(A[1]); bpy.ops.render.render(write_still=True); print('PREVIEW',A[0])
