import bpy, bmesh, math, sys, mathutils, os, random
RES=int(sys.argv[-6]); SAMPLES=int(sys.argv[-5]); ROOM=sys.argv[-4]; ORIENT=sys.argv[-3]; FRAMES=sys.argv[-2].split(','); OUT=sys.argv[-1]
BBOX=os.environ.get('BBOX'); ONLYWRAP=os.environ.get('ONLYWRAP')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=float(os.environ.get('EXPO','-3.5'))
sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=4
def M(name,col,rough=0.5,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k].default_value=v
    return m
def box(name,size,loc,mat,bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(scale=True)
    if bevel: b=o.modifiers.new('bv','BEVEL'); b.width=bevel; b.segments=4; b.limit_method='ANGLE'
    o.data.materials.append(mat); 
    for p in o.data.polygons: p.use_smooth=True
    return o
def pillow(name,W,H,T,loc,rot,mat,n=28):
    bm=bmesh.new(); vs={}
    for side in (-1,1):
        for i in range(n+1):
            for j in range(n+1):
                u=-1+2*i/n; v=-1+2*j/n; d=T*((1-u*u)*(1-v*v))**0.55
                x=u*W/2*(1-0.07*v*v); z=v*H/2*(1-0.07*u*u)
                vs[side,i,j]=bm.verts.new((x,side*d,z))
    for side in (-1,1):
        for i in range(n):
            for j in range(n):
                q=[vs[side,i,j],vs[side,i+1,j],vs[side,i+1,j+1],vs[side,i,j+1]]
                bm.faces.new(q if side>0 else q[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    o.location=loc; o.rotation_euler=rot; me.materials.append(mat); s_=o.modifiers.new('ss','SUBSURF'); s_.levels=s_.render_levels=1; return o
def puff(name,size,loc,mat,bevel,level=2,rot=(0,0,0)):
    o=box(name,size,loc,mat,bevel); s=o.modifiers.new('ss','SUBSURF'); s.levels=s.render_levels=level; o.rotation_euler=rot; return o
def noise_mat(name,c0,c1,scale,rough,bump=0.05):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=8
    cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1); l.new(nz.outputs['Fac'],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; l.new(nz.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def wood_mat(name,c0,c1,rough=0.45,scale=(1,1,1),rings=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; l.new(tc.outputs['Object'],mp.inputs[0])
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; nz.inputs['Detail'].default_value=6; nz.inputs['Distortion'].default_value=1.5; l.new(mp.outputs[0],nz.inputs['Vector'])
    wv=n.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.inputs['Scale'].default_value=1.2; wv.inputs['Distortion'].default_value=6; wv.inputs['Detail'].default_value=3; l.new(mp.outputs[0],wv.inputs['Vector'])
    mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=0.35 if rings else 1.0; l.new(nz.outputs['Fac'],mx.inputs[0]); (l.new(wv.outputs['Fac'],mx.inputs[2]) if rings else None)
    cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1); l.new(mx.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.04; l.new(mx.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m

# ---------- the framed print ----------
AW,AH=(0.36,0.45) if ORIENT=='p' else (0.45,0.36) if ORIENT=='l' else (0.4,0.4)     # art window (4:5, 5:4 or square)
MAT=0.035; FW=0.028; FD=0.032
CZ=1.45 if ROOM=='living' else 1.5; WALLY=0.0
ow,oh=AW+2*MAT+2*FW, AH+2*MAT+2*FW
def frame_obj(mat):
    bm=bmesh.new()
    def rect(w,h,y):
        return [bm.verts.new((sx*w/2,y,sz*h/2+CZ)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    o_f=rect(ow,oh,-FD); i_f=rect(ow-2*FW,oh-2*FW,-FD); o_b=rect(ow,oh,-0.002); i_b=rect(ow-2*FW,oh-2*FW,-0.002)
    for i in range(4):
        j=(i+1)%4
        bm.faces.new((o_f[i],o_f[j],i_f[j],i_f[i])); bm.faces.new((o_b[j],o_b[i],o_f[i],o_f[j])); bm.faces.new((i_f[i],i_f[j],i_b[j],i_b[i])); bm.faces.new((i_b[i],i_b[j],o_b[j],o_b[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('frame'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('frame',me); sc.collection.objects.link(o)
    b=o.modifiers.new('bv','BEVEL'); b.width=0.0025; b.segments=3; o.data.materials.append(mat); return o
FRAME_MATS={'black':M('fblack',(0.018,0.018,0.02),0.35),'white':M('fwhite',(0.82,0.81,0.78),0.4),'oak':wood_mat('foak',(0.5,0.34,0.19),(0.6,0.43,0.25),0.4,(40,40,40),rings=0)}
frame=frame_obj(FRAME_MATS[FRAMES[0]])
# mat board with a bevelled window, art paper behind it, glass in front
bm=bmesh.new(); mw,mh=ow-2*FW,oh-2*FW; MY=-0.012
outer=[bm.verts.new((sx*mw/2,MY,sz*mh/2+CZ)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
inner=[bm.verts.new((sx*AW/2,MY,sz*AH/2+CZ)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
inner2=[bm.verts.new((sx*(AW/2-0.003),MY+0.0018,sz*(AH/2-0.003)+CZ)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
for i in range(4):
    j=(i+1)%4; bm.faces.new((outer[i],outer[j],inner[j],inner[i])); bm.faces.new((inner[i],inner[j],inner2[j],inner2[i]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
me=bpy.data.meshes.new('mat'); bm.to_mesh(me); bm.free(); matb=bpy.data.objects.new('matboard',me); sc.collection.objects.link(matb)
for p in me.polygons: p.normal  # noqa
matb.data.materials.append(noise_mat('matboard',(0.86,0.85,0.82),(0.88,0.87,0.84),400,0.85,0.02))
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,MY+0.0025,CZ),rotation=(math.pi/2,0,0)); art=bpy.context.object; art.scale=(AW+0.01,AH+0.01,1)
bpy.ops.object.transform_apply(scale=True)
pm=bpy.data.materials.new('print'); pm.use_nodes=True; nt=pm.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=0.7
alb=n.new('ShaderNodeRGB'); alb.name='ALB'; alb.outputs[0].default_value=(0.85,0.85,0.83,1); l.new(alb.outputs[0],b.inputs['Base Color'])
uvn=n.new('ShaderNodeUVMap'); uvn.name='UV'
art.data.materials.append(pm)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-FD+0.004,CZ),rotation=(math.pi/2,0,0)); glass=bpy.context.object; glass.scale=(ow-2*FW+0.004,oh-2*FW+0.004,1)
bpy.ops.object.transform_apply(scale=True)
gm=M('glass',(1,1,1),0.0,**{'Transmission Weight':1.0,'IOR':1.5}); glass.data.materials.append(gm)
glass.visible_shadow=False
# ---------- room ----------
if ROOM=='living':
    wall=noise_mat('wall',(0.70,0.64,0.56),(0.74,0.68,0.6),60,0.92,0.03); floor=wood_mat('floor',(0.30,0.19,0.11),(0.48,0.33,0.2),0.35,(0.6,6,1))
else:
    wall=noise_mat('wall',(0.84,0.84,0.82),(0.86,0.86,0.84),60,0.92,0.02); floor=noise_mat('floor',(0.36,0.35,0.34),(0.46,0.45,0.43),8,0.55,0.15)
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,0.001,3),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(wall)
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,-5,0)); bpy.context.object.data.materials.append(floor)
# skirting board
box('skirt',(12,0.015,0.09),(0,-0.008,0.045),M('skirt',(0.8,0.78,0.74) if ROOM=='living' else (0.86,0.86,0.84),0.4),0.003)
if ROOM=='living':
    fab=noise_mat('sofa',(0.62,0.57,0.5),(0.66,0.61,0.54),300,0.95,0.15)
    SY=-0.5; L=2.1
    box('base',(L,0.9,0.26),(0,SY-0.05,0.25),fab,0.04)
    box('back',(L,0.22,0.5),(0,SY+0.29,0.6),fab,0.07)
    for sx in (-1,1): box('arm',(0.2,0.9,0.42),(sx*(L/2-0.1),SY-0.05,0.55),fab,0.07)
    for i,x in enumerate((-0.42,0.42)): puff('cush',(0.83,0.74,0.16),(x,SY-0.1,0.46),fab,0.05)
    for i,x in enumerate((-0.42,0.42)): puff('bc',(0.82,0.2,0.46),(x,SY+0.12,0.76),fab,0.07,2,(math.radians(-10),0,0))
    pil=noise_mat('pillow',(0.36,0.42,0.38),(0.4,0.46,0.42),400,0.95,0.2); pil2=noise_mat('pillow2',(0.78,0.74,0.66),(0.82,0.78,0.7),400,0.95,0.2)
    pillow('pillow',0.42,0.42,0.08,(-0.5,SY-0.0,0.75),(math.radians(-14),0,math.radians(10)),pil)
    pillow('pillow2',0.38,0.38,0.075,(0.56,SY+0.0,0.73),(math.radians(-12),0,math.radians(-14)),pil2)
    legm=M('leg',(0.1,0.07,0.05),0.4)
    for sx in (-1,1):
        for sy in (-0.42,0.35): box('leg',(0.04,0.04,0.12),(sx*(L/2-0.08),SY+sy,0.06),legm,0.005)
    # side table with a vase
    oak=wood_mat('table',(0.36,0.23,0.12),(0.56,0.4,0.24),0.4,(1,1,1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25,depth=0.03,location=(1.45,-0.45,0.55),vertices=96); bpy.context.object.data.materials.append(oak)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025,depth=0.54,location=(1.45,-0.45,0.27)); bpy.context.object.data.materials.append(oak)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09,location=(1.42,-0.43,0.66),segments=64,ring_count=32); v=bpy.context.object; v.scale=(1,1,1.3)
    for p in v.data.polygons: p.use_smooth=True
    v.data.materials.append(M('vase',(0.75,0.72,0.66),0.3))
    # floor lamp on the left
    lm=M('lamp',(0.05,0.05,0.05),0.3,**{'Metallic':1.0})
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=1.5,location=(-1.55,-0.35,0.75)); bpy.context.object.data.materials.append(lm)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14,depth=0.02,location=(-1.55,-0.35,0.01)); bpy.context.object.data.materials.append(lm)
    bpy.ops.mesh.primitive_cone_add(radius1=0.22,radius2=0.15,depth=0.26,location=(-1.55,-0.35,1.55),vertices=64); sh=bpy.context.object
    sh.data.materials.append(M('shade',(0.9,0.86,0.78),0.8,**{'Transmission Weight':0.3}))
    # rug
    box('rug',(2.6,1.6,0.01),(0,-1.2,0.005),noise_mat('rug',(0.55,0.5,0.44),(0.6,0.55,0.49),200,0.98,0.3),0.003)
    # window light from the left, warm room
    bpy.ops.object.light_add(type='AREA',location=(-3.2,-1.6,2.2)); k=bpy.context.object; k.data.shape='RECTANGLE'; k.data.size=1.6; k.data.size_y=2.0; k.data.energy=1400; k.data.color=(1,0.96,0.9)
    k.rotation_euler=(mathutils.Vector((0,0,1.2))-k.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(1.5,-3.5,2.4)); f=bpy.context.object; f.data.size=2.5; f.data.energy=300
    f.rotation_euler=(mathutils.Vector((0,0,1.2))-f.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(0,-3.6,1.25)); cam=bpy.context.object; cam.data.lens=92
    cam.rotation_euler=(mathutils.Vector((0,0,1.24))-cam.location).to_track_quat('-Z','Y').to_euler()
    wcol=(0.9,0.85,0.78); wstr=0.25
else:
    # gallery: bench, track spotlight pooling on the print
    oak=wood_mat('bench',(0.4,0.27,0.15),(0.6,0.44,0.27),0.4,(1,1,1))
    box('bench',(1.1,0.38,0.05),(0,-0.75,0.45),oak,0.01)
    for sx in (-1,1): box('bl',(0.05,0.36,0.43),(sx*0.47,-0.75,0.215),M('steel',(0.05,0.05,0.05),0.35,**{'Metallic':1.0}),0.004)
    bpy.ops.object.light_add(type='SPOT',location=(0,-1.3,3.0)); s=bpy.context.object; s.data.energy=650; s.data.spot_size=math.radians(50); s.data.spot_blend=0.6; s.data.shadow_soft_size=0.08; s.data.color=(1,0.95,0.88)
    s.rotation_euler=(mathutils.Vector((0,0,CZ))-s.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(0,-3.5,2.8)); f=bpy.context.object; f.data.size=4; f.data.energy=1000
    f.rotation_euler=(mathutils.Vector((0,0,1.4))-f.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(0,-3.3,1.42)); cam=bpy.context.object; cam.data.lens=82
    cam.rotation_euler=(mathutils.Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
    wcol=(0.9,0.9,0.9); wstr=0.3
sc.camera=cam
for o in sc.objects:   # no bright light streaks on the glass
    if o.type=='LIGHT': o.visible_glossy=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*wcol,1); w.node_tree.nodes['Background'].inputs[1].default_value=wstr
def border(on):
    sc.render.use_border=bool(on and BBOX); sc.render.use_crop_to_border=False
    if on and BBOX:
        x0,y0,x1,y1=[int(v) for v in BBOX.split(',')]; R=sc.render.resolution_x
        sc.render.border_min_x=x0/R; sc.render.border_max_x=x1/R; sc.render.border_min_y=1-y1/R; sc.render.border_max_y=1-y0/R
def go(p): sc.render.filepath=p; bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format='PNG'
if not ONLYWRAP:
    FBOX=os.environ.get('FBOX')
    for i,fr in enumerate(FRAMES):
        frame.data.materials[0]=FRAME_MATS[fr]
        alb.outputs[0].default_value=(0.85,0.85,0.83,1)
        if i==0 and not os.environ.get('CROPONLY'): border(False)
        else: BB=BBOX; BBOX=FBOX; border(True); BBOX=BB
        go(f'{OUT}_{fr}_pw.png')
        if os.environ.get('NOPB'): continue
        alb.outputs[0].default_value=(0,0,0,1); border(True); go(f'{OUT}_{fr}_pb.png'); border(False)
if os.environ.get('NOWRAP'): sys.exit(0)
# wrap pass: the art plane's UV as emission, everything else black, glass hidden
glass.hide_render=True
blk=bpy.data.materials.new('blk'); blk.use_nodes=True; bn=blk.node_tree.nodes; bn.remove(bn['Principled BSDF']); e=bn.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); blk.node_tree.links.new(e.outputs[0],bn['Material Output'].inputs[0])
e2=nt.nodes.new('ShaderNodeEmission'); cmb=nt.nodes.new('ShaderNodeCombineXYZ'); sp=nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(uvn.outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[0],cmb.inputs[0]); nt.links.new(sp.outputs[1],cmb.inputs[1]); cmb.inputs[2].default_value=1
nt.links.new(cmb.outputs[0],e2.inputs[0]); nt.links.new(e2.outputs[0],nt.nodes['Material Output'].inputs[0])
for o in sc.objects:
    if o.type=='MESH':
        for s_ in o.material_slots:
            if s_.material!=pm: s_.material=blk
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
w.node_tree.nodes['Background'].inputs[1].default_value=0
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; go(f'{OUT}_wrap.exr'); print('done')
