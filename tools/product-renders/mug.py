import bpy, bmesh, math, sys, mathutils
import os
BBOX=os.environ.get('BBOX'); ONLYWRAP=os.environ.get('ONLYWRAP')
def border(on):
    sc=bpy.context.scene; sc.render.use_border=bool(on and BBOX); sc.render.use_crop_to_border=False
    if on and BBOX:
        x0,y0,x1,y1=[int(v) for v in BBOX.split(',')]; R=sc.render.resolution_x
        sc.render.border_min_x=x0/R; sc.render.border_max_x=x1/R; sc.render.border_min_y=1-y1/R; sc.render.border_max_y=1-y0/R

RES=int(sys.argv[-2]); SAMPLES=int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.render.film_transparent=False
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-1.4
R=0.041; H=0.096; T=0.0045
def mat(name,col,rough,spec=0.5,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.03
    return m,b
# ---- mug body: lathe of a profile (outer wall, rim, inner wall, inner floor), smooth
prof=[(0.0,0.004),(R-0.006,0.0),(R-0.0015,0.0015),(R,0.007),(R,H-0.002),(R-0.0006,H),(R-T+0.0006,H),(R-T,H-0.002),(R-T,0.012),(R-T-0.006,0.008),(0.0,0.008)]
bm=bmesh.new(); N=160
rings=[]
for k in range(N):
    a=2*math.pi*k/N; ring=[bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in prof]; rings.append(ring)
for k in range(N):
    A=rings[k]; B=rings[(k+1)%N]
    for i in range(len(prof)-1):
        try: bm.faces.new((A[i],B[i],B[i+1],A[i+1]))
        except: pass
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
me=bpy.data.meshes.new('mug'); bm.to_mesh(me); bm.free()
mug=bpy.data.objects.new('mug',me); sc.collection.objects.link(mug)
for p in me.polygons: p.use_smooth=True
mod=mug.modifiers.new('sub','SUBSURF'); mod.levels=1; mod.render_levels=2
# materials: 0 glaze, 1 print area (outer wall) with AOV of its wrap coordinates
glaze,_=mat('glaze',(0.86,0.86,0.85),0.06,coat=0.6)
pm=bpy.data.materials.new('print'); pm.use_nodes=True; nt=pm.node_tree; n=nt.nodes; l=nt.links
b=n['Principled BSDF']; b.inputs['Roughness'].default_value=0.06; b.inputs['Coat Weight'].default_value=0.6; b.inputs['Coat Roughness'].default_value=0.03
alb=n.new('ShaderNodeRGB'); alb.name='ALB'; alb.outputs[0].default_value=(0.86,0.86,0.85,1); l.new(alb.outputs[0],b.inputs['Base Color'])
tc=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sep.inputs[0])
at=n.new('ShaderNodeMath'); at.operation='ARCTAN2'; l.new(sep.outputs[1],at.inputs[0]); l.new(sep.outputs[0],at.inputs[1])
comb=n.new('ShaderNodeCombineXYZ'); l.new(at.outputs[0],comb.inputs[0]); l.new(sep.outputs[2],comb.inputs[1]); comb.inputs[2].default_value=1.0
aov=n.new('ShaderNodeOutputAOV'); aov.aov_name='wrap'; l.new(comb.outputs[0],aov.inputs['Color'])
mug.data.materials.append(glaze); mug.data.materials.append(pm)
for p in me.polygons:
    c=p.center; r=math.hypot(c.x,c.y)
    if r>R-0.0008 and abs(p.normal.z)<0.2 and 0.006<c.z<H-0.004: p.material_index=1
# handle: D-shaped tube, ends buried in the wall
bpy.ops.mesh.primitive_torus_add(major_radius=0.026,minor_radius=0.0058,major_segments=96,minor_segments=32,location=(R+0.004,0,H*0.52),rotation=(math.pi/2,0,0))
hd=bpy.context.object; hd.scale=(1.0,1.0,1.18)
bpy.ops.object.transform_apply(scale=True,rotation=True,location=False)
bm=bmesh.new(); bm.from_mesh(hd.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (hd.location.x+v.co.x)<R-0.003],context='VERTS'); bm.to_mesh(hd.data); bm.free()
for p in hd.data.polygons: p.use_smooth=True
hd.data.materials.append(glaze)
# table: warm, matte stone-like surface with a little variation
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,0)); tab=bpy.context.object
tm=bpy.data.materials.new('table'); tm.use_nodes=True; nt=tm.node_tree; n=nt.nodes; l=nt.links; tb=n['Principled BSDF']; tb.inputs['Roughness'].default_value=0.55
nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; nz.inputs['Detail'].default_value=8
cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(0.36,0.30,0.25,1); cr.color_ramp.elements[1].color=(0.43,0.37,0.31,1)
l.new(nz.outputs['Fac'],cr.inputs[0]); l.new(cr.outputs[0],tb.inputs['Base Color'])
bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.08; l.new(nz.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],tb.inputs['Normal'])
tab.data.materials.append(tm)
# back wall
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0.45,0.5),rotation=(math.pi/2,0,0)); wall=bpy.context.object
wm,_=mat('wall',(0.78,0.74,0.69),0.9); wall.data.materials.append(wm)
# light: big soft window from the left, small fill from the right, warm room
bpy.ops.object.light_add(type='AREA',location=(-0.45,-0.25,0.42)); k=bpy.context.object; k.data.shape='RECTANGLE'; k.data.size=0.6; k.data.size_y=0.9; k.data.energy=22
k.rotation_euler=(mathutils.Vector((0,0,0.06))-k.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(0.5,-0.4,0.25)); f=bpy.context.object; f.data.size=0.8; f.data.energy=4
f.rotation_euler=(mathutils.Vector((0,0,0.05))-f.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.85,0.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.12
# camera a little above, mug turned so the handle shows on the right
mug.rotation_euler=(0,0,math.radians(-8)); hd.rotation_euler=mug.rotation_euler
bpy.ops.object.camera_add(location=(0,-0.58,0.27)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=85
cam.rotation_euler=(mathutils.Vector((0.006,0,0.05))-cam.location).to_track_quat('-Z','Y').to_euler()
# passes
vl=sc.view_layers[0]; a=vl.aovs.add(); a.name='wrap'; a.type='COLOR'
def go(path,albedo,aovpass=False):
    pm.node_tree.nodes['ALB'].outputs[0].default_value=(*albedo,1)
    sc.render.filepath=path
    if aovpass:
        sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.view_settings.view_transform='Standard'
        blk=bpy.data.materials.new('blk'); blk.use_nodes=True; bn=blk.node_tree.nodes; bn.remove(bn['Principled BSDF']); e=bn.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); blk.node_tree.links.new(e.outputs[0],bn['Material Output'].inputs[0])
        nt=pm.node_tree; e2=nt.nodes.new('ShaderNodeEmission'); nt.links.new(nt.nodes['Combine XYZ'].outputs[0],e2.inputs[0]); nt.links.new(e2.outputs[0],nt.nodes['Material Output'].inputs[0])
        for o in sc.objects:
            if o.type=='MESH':
                for i,sl in enumerate(o.material_slots):
                    if sl.material!=pm: sl.material=blk
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    else:
        sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
    bpy.ops.render.render(write_still=True)
if not ONLYWRAP:
    border(True); go('/home/user/work/r3d/final/mug_white_pw.png',(0.86,0.86,0.85)); go('/home/user/work/r3d/final/mug_white_pb.png',(0.0,0.0,0.0)); border(False)
sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'
go('/home/user/work/r3d/final/mug_wrap.exr',(0,0,0),True)
print('done')
