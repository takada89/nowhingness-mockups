import bpy, bmesh, math, sys, mathutils, os
COLS_ENV=tuple((k,tuple(float(x) for x in v.split(','))) for k,v in (p.split(':') for p in os.environ['COLS'].split(';'))) if os.environ.get('COLS') else (('black',(0.012,0.012,0.013)),('white',(0.8,0.8,0.78)))
BBOX=os.environ.get('BBOX'); ONLYWRAP=os.environ.get('ONLYWRAP')
RES=int(sys.argv[-3]); SAMPLES=int(sys.argv[-2]); OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=float(os.environ.get('EXPO','-2.2'))
def border(on):
    sc.render.use_border=bool(on and BBOX); sc.render.use_crop_to_border=False
    if on and BBOX:
        x0,y0,x1,y1=[int(v) for v in BBOX.split(',')]; R=sc.render.resolution_x
        sc.render.border_min_x=x0/R; sc.render.border_max_x=x1/R; sc.render.border_min_y=1-y1/R; sc.render.border_max_y=1-y0/R
W,H,R,T=0.078,0.162,0.012,0.011
def rrect(w,h,r,n=12):
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def slab(name,w,h,r,z0,z1,uv=False):
    bm=bmesh.new(); bot=[bm.verts.new((x,y,z0)) for x,y in rrect(w,h,r)]; top=[bm.verts.new((x,y,z1)) for x,y in rrect(w,h,r)]
    ft=bm.faces.new(top); fb=bm.faces.new(bot[::-1]); n=len(top)
    for i in range(n): bm.faces.new((bot[i],bot[(i+1)%n],top[(i+1)%n],top[i]))
    if uv:
        lay=bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for lp in f.loops: co=lp.vert.co; lp[lay].uv=((co.x+W/2)/W,(co.y+H/2)/H)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o,ft
def matl(name,c,rough,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k].default_value=v
    return m
case,_=slab('case',W,H,R,0,T,True)
# print material on the back face, case colour on the sides
fab=bpy.data.materials.new('fab'); fab.use_nodes=True; nt=fab.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']
b.inputs['Roughness'].default_value=0.32; b.inputs['Coat Weight'].default_value=0.2; b.inputs['Coat Roughness'].default_value=0.12
pr=n.new('ShaderNodeRGB'); pr.name='PRC'; l.new(pr.outputs[0],b.inputs['Base Color']); uvn=n.new('ShaderNodeUVMap'); uvn.name='UV'
side=matl('side',(0.012,0.012,0.013),0.45)
case.data.materials.append(side); case.data.materials.append(fab)
for p in case.data.polygons:
    p.use_smooth=False; p.material_index=1 if p.normal.z>0.9 else 0
# camera opening, top left of the back
CS=0.036; cx=-W/2+0.006+CS/2; cy=H/2-0.006-CS/2
cut,_=slab('cut',CS,CS,0.008,T-0.02,T+0.01); cut.location=(cx,cy,0); cut.hide_render=True; cut.hide_viewport=True
bo=case.modifiers.new('bool','BOOLEAN'); bo.operation='DIFFERENCE'; bo.object=cut; bo.solver='EXACT'
bv=case.modifiers.new('bv','BEVEL'); bv.width=0.0032; bv.segments=6; bv.limit_method='ANGLE'; bv.harden_normals=False
case.modifiers.new('wn','WEIGHTED_NORMAL')
phone,_=slab('phone',W-0.003,H-0.003,R-0.001,0.0005,T-0.0025); phone.data.materials.append(matl('ph',(0.03,0.03,0.035),0.25,**{'Metallic':0.6}))
lensm=matl('lens',(0.004,0.004,0.005),0.05,**{'Coat Weight':1.0}); ringm=matl('ring',(0.5,0.5,0.52),0.25,**{'Metallic':1.0})
for dx,dy,rr in ((-0.0085,0.0085,0.0066),(-0.0085,-0.0085,0.0066),(0.0088,0.0,0.0066)):
    bpy.ops.mesh.primitive_cylinder_add(radius=rr+0.0012,depth=0.0028,location=(cx+dx,cy+dy,T-0.0012),vertices=64); o=bpy.context.object; o.data.materials.append(ringm)
    bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=0.0016,location=(cx+dx,cy+dy,T+0.0002),vertices=64); o=bpy.context.object; o.data.materials.append(lensm)
    for p in o.data.polygons: p.use_smooth=True
bpy.ops.mesh.primitive_cylinder_add(radius=0.0022,depth=0.001,location=(cx+0.0088,cy+0.0115,T-0.002),vertices=32); bpy.context.object.data.materials.append(matl('flash',(0.9,0.85,0.6),0.2))
grp=[o for o in sc.objects if o.type=='MESH']
root=bpy.data.objects.new('root',None); sc.collection.objects.link(root)
for o in grp: o.parent=root
root.rotation_euler=(0,0,math.radians(-14))
# surface, light, camera
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,0)); tbl=bpy.context.object
tm=matl('tbl',(0.62,0.58,0.53),0.85); tn=tm.node_tree; nz=tn.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900; bp=tn.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.04
tn.links.new(nz.outputs['Fac'],bp.inputs['Height']); tn.links.new(bp.outputs[0],tn.nodes['Principled BSDF'].inputs['Normal']); tbl.data.materials.append(tm)
bpy.ops.object.light_add(type='AREA',location=(-0.25,0.2,0.45)); k=bpy.context.object; k.data.size=0.7; k.data.energy=26; k.data.color=(1,0.97,0.92)
k.rotation_euler=(mathutils.Vector((0,0,0))-k.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(0.3,-0.3,0.3)); f=bpy.context.object; f.data.size=0.6; f.data.energy=6
f.rotation_euler=(mathutils.Vector((0,0,0))-f.location).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.88,0.85,1); wd.node_tree.nodes['Background'].inputs[1].default_value=0.25
bpy.ops.object.camera_add(location=(0.0,-0.17,0.27)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=62
cam.rotation_euler=(mathutils.Vector((0,0.002,0))-cam.location).to_track_quat('-Z','Y').to_euler()
def setc(m,key,c): m.node_tree.nodes[key].outputs[0].default_value=(*c,1)
def go(p): sc.render.filepath=p; bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format='PNG'
for cname,c in (COLS_ENV if not ONLYWRAP else ()):
    side.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    setc(fab,'PRC',(0.8,0.8,0.78)); border(True); go(f'{OUT}_{cname}_pw.png')
    setc(fab,'PRC',(0,0,0)); go(f'{OUT}_{cname}_pb.png'); border(False)
    setc(fab,'PRC',c); go(f'{OUT}_{cname}_plain.png')
# wrap pass
blk=bpy.data.materials.new('blk'); blk.use_nodes=True; bn=blk.node_tree.nodes; bn.remove(bn['Principled BSDF']); e=bn.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); blk.node_tree.links.new(e.outputs[0],bn['Material Output'].inputs[0])
e2=nt.nodes.new('ShaderNodeEmission'); cmb=nt.nodes.new('ShaderNodeCombineXYZ'); sp=nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(uvn.outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[0],cmb.inputs[0]); nt.links.new(sp.outputs[1],cmb.inputs[1]); cmb.inputs[2].default_value=1
nt.links.new(cmb.outputs[0],e2.inputs[0]); nt.links.new(e2.outputs[0],nt.nodes['Material Output'].inputs[0])
for o in sc.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            if s.material!=fab: s.material=blk
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
wd.node_tree.nodes['Background'].inputs[1].default_value=0
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; go(f'{OUT}_wrap.exr'); print('done')
