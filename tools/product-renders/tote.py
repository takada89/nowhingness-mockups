import bpy, bmesh, math, sys, mathutils, random
import os
COLS_ENV=tuple((k,tuple(float(x) for x in v.split(','))) for k,v in (p.split(':') for p in os.environ['COLS'].split(';'))) if os.environ.get('COLS') else (('natural',(0.62,0.55,0.42)),('black',(0.012,0.012,0.013)))
BBOX=os.environ.get('BBOX'); ONLYWRAP=os.environ.get('ONLYWRAP')
def border(on):
    sc=bpy.context.scene; sc.render.use_border=bool(on and BBOX); sc.render.use_crop_to_border=False
    if on and BBOX:
        x0,y0,x1,y1=[int(v) for v in BBOX.split(',')]; R=sc.render.resolution_x
        sc.render.border_min_x=x0/R; sc.render.border_max_x=x1/R; sc.render.border_min_y=1-y1/R; sc.render.border_max_y=1-y0/R

RES=int(sys.argv[-3]); SAMPLES=int(sys.argv[-2]); OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-1.4
BW=0.38; BH=0.42; TOP=0.0; step=0.0065
def sheet(name,y0,uvon=True):
    bm=bmesh.new(); nx=int(BW/step)+1; nz=int(BH/step)+1; g={}
    for j in range(nz):
        for i in range(nx): g[(i,j)]=bm.verts.new((-BW/2+BW*i/(nx-1),y0,TOP-BH*j/(nz-1)))
    for j in range(nz-1):
        for i in range(nx-1): bm.faces.new((g[(i,j)],g[(i+1,j)],g[(i+1,j+1)],g[(i,j+1)]))
    uv=bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: co=lp.vert.co; lp[uv].uv=((co.x+BW/2)/BW,(co.z+BH)/BH)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob
front=sheet('front',0.0); back=sheet('back',0.022)
TABX=0.105
# drape: folds run down from where the straps pull, the middle bellies out, the corners crease (same layout as the 2D version)
F=[[-0.27,0.1,-0.33,0.75,0.035,0.7],[-0.27,0.1,-0.12,0.6,0.03,-0.55],[0.27,0.1,0.33,0.72,0.035,0.65],[0.27,0.1,0.12,0.62,0.03,-0.5],
   [0,0.08,0.02,0.5,0.05,-0.35],[-0.45,0.85,-0.3,1.05,0.03,0.6],[0.45,0.85,0.3,1.05,0.03,0.55],[-0.2,0.95,0.2,0.98,0.06,0.35],
   [-0.47,0.3,-0.45,0.9,0.04,-0.6],[0.47,0.3,0.45,0.9,0.04,-0.6]]
random.seed(23)
for i in range(6):
    xx=-0.4+random.random()*0.8; yy=0.2+random.random()*0.8; an=math.pi/2+(random.random()-0.5)*0.8; l=0.05+random.random()*0.12
    F.append([xx,yy,xx+math.cos(an)*l,yy+math.sin(an)*l,0.01+random.random()*0.01,(1 if random.random()<0.5 else -1)*(0.3+random.random()*0.4)])
F=[(a*BW,-b*BW,c*BW,-d*BW,w*BW,amp) for a,b,c,d,w,amp in F]
def drape(x,z):
    h=0
    for x1,z1,x2,z2,w,a in F:
        vx,vz=x2-x1,z2-z1; L=vx*vx+vz*vz; t=max(0,min(1,((x-x1)*vx+(z-z1)*vz)/L)); dx=x-(x1+vx*t); dz=z-(z1+vz*t)
        h+=a*w*0.45*math.sin(math.pi*(0.08+0.84*t))**0.7*math.exp(-(dx*dx+dz*dz)/(w*w))
    d=-(z-TOP)/BH; belly=0.018*math.sin(math.pi*min(1,d))*math.cos(math.pi*x/BW)**1.5
    sag=0.004*math.exp(-((z-TOP)/0.03)**2)*math.cos(math.pi*x/(2*TABX))**2 if abs(x)<TABX else 0
    return -(h+belly)+sag
for v in front.data.vertices: v.co.y=drape(v.co.x,v.co.z)
# the top edge dips a little between the straps
for v in front.data.vertices:
    if abs(v.co.x)<TABX: v.co.z-=0.008*math.cos(math.pi*v.co.x/(2*TABX))**2*max(0,1-(TOP-v.co.z)/0.12)
for o in (front,back):
    s=o.modifiers.new('sol','SOLIDIFY'); s.thickness=0.0018; s.offset=1 if o is front else -1
    sd=o.modifiers.new('sub','SUBSURF'); sd.levels=1; sd.render_levels=2
# canvas material with weave bump; print colour inside a UV box
def canvas(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=0.95
    alb=n.new('ShaderNodeRGB'); alb.name='ALB'
    w1=n.new('ShaderNodeTexWave'); w1.bands_direction='X'; w1.inputs['Scale'].default_value=520; w2=n.new('ShaderNodeTexWave'); w2.bands_direction='Y'; w2.inputs['Scale'].default_value=520
    tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],w1.inputs['Vector']); l.new(tc.outputs['Object'],w2.inputs['Vector'])
    mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY'; l.new(w1.outputs['Fac'],mx.inputs[0]); l.new(w2.outputs['Fac'],mx.inputs[1])
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=300; ad=n.new('ShaderNodeMath'); ad.operation='ADD'; l.new(mx.outputs[0],ad.inputs[0]); l.new(nz.outputs['Fac'],ad.inputs[1])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.18; bp.inputs['Distance'].default_value=0.0006; l.new(ad.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    # slub: slight colour variation in the cotton
    cr=n.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.blend_type='MULTIPLY'; cr.inputs['Factor'].default_value=0.12; l.new(nz.outputs['Color'],cr.inputs[7])
    uvn=n.new('ShaderNodeUVMap'); uvn.name='UV'; sep=n.new('ShaderNodeSeparateXYZ'); l.new(uvn.outputs[0],sep.inputs[0])
    def rng_(inp,lo,hi):
        a=n.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=lo; l.new(inp,a.inputs[0])
        bb=n.new('ShaderNodeMath'); bb.operation='LESS_THAN'; bb.inputs[1].default_value=hi; l.new(inp,bb.inputs[0])
        mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(a.outputs[0],mm.inputs[0]); l.new(bb.outputs[0],mm.inputs[1]); return mm.outputs[0]
    mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(rng_(sep.outputs[0],0.08,0.92),mm.inputs[0]); l.new(rng_(sep.outputs[1],0.06,0.84),mm.inputs[1])
    pr=n.new('ShaderNodeRGB'); pr.name='PRC'; mix=n.new('ShaderNodeMix'); mix.data_type='RGBA'; l.new(mm.outputs[0],mix.inputs['Factor']); l.new(alb.outputs[0],mix.inputs[6]); l.new(pr.outputs[0],mix.inputs[7])
    l.new(mix.outputs[2],cr.inputs[6]); l.new(cr.outputs[2],b.inputs['Base Color'])
    return m
fab=canvas('fab'); front.data.materials.append(fab)
plain=canvas('plain'); back.data.materials.append(plain)
# straps: flat webbing from the tabs up to a wooden peg
PEG=(0,0.0,0.30)
def strap(sx):
    cu=bpy.data.curves.new('strap','CURVE'); cu.dimensions='3D'; cu.extrude=0.0; cu.bevel_mode='PROFILE'
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(1)
    a=sp.bezier_points[0]; a.co=(sx*TABX,-0.003,TOP-0.03); a.handle_left=(sx*TABX,-0.003,TOP-0.06); a.handle_right=(sx*TABX*0.95,-0.006,TOP+0.12)
    b=sp.bezier_points[1]; b.co=(sx*0.012,0.0,PEG[2]-0.006); b.handle_left=(sx*0.06,-0.004,PEG[2]-0.08); b.handle_right=(sx*0.0,0.0,PEG[2]+0.02)
    ob=bpy.data.objects.new('strap',cu); sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    # make a flat ribbon by converting to mesh and extruding sideways
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob)
    bm=bmesh.new(); bm.from_mesh(me); pts=[v.co.copy() for v in bm.verts]; bm.free()
    bm=bmesh.new(); W=0.034; prev=None; vs=[]
    for i,p in enumerate(pts):
        nxt=pts[min(i+1,len(pts)-1)]; prv=pts[max(i-1,0)]; t=(nxt-prv).normalized(); side=t.cross(mathutils.Vector((0,1,0))).normalized()
        vs.append((bm.verts.new(p+side*W/2),bm.verts.new(p-side*W/2)))
    for i in range(len(vs)-1): bm.faces.new((vs[i][0],vs[i+1][0],vs[i+1][1],vs[i][1]))
    me2=bpy.data.meshes.new('s'); bm.to_mesh(me2); bm.free(); o=bpy.data.objects.new('strap',me2); sc.collection.objects.link(o)
    for p in me2.polygons: p.use_smooth=False
    s=o.modifiers.new('sol','SOLIDIFY'); s.thickness=0.002; o.data.materials.append(plain); return o
for sx in (-1,1): strap(sx)
bpy.ops.mesh.primitive_cylinder_add(radius=0.011,depth=0.05,location=(0,0.0,PEG[2]),rotation=(math.pi/2,0,0)); peg=bpy.context.object
pm=bpy.data.materials.new('peg'); pm.use_nodes=True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.32,0.2,0.11,1); pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.4; peg.data.materials.append(pm)
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0.03,0),rotation=(math.pi/2,0,0)); wall=bpy.context.object
wm=bpy.data.materials.new('wall'); wm.use_nodes=True; wb=wm.node_tree.nodes['Principled BSDF']; wb.inputs['Base Color'].default_value=(0.62,0.6,0.57,1); wb.inputs['Roughness'].default_value=0.95
wn=wm.node_tree.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=80; wbp=wm.node_tree.nodes.new('ShaderNodeBump'); wbp.inputs['Strength'].default_value=0.05
wm.node_tree.links.new(wn.outputs['Fac'],wbp.inputs['Height']); wm.node_tree.links.new(wbp.outputs[0],wb.inputs['Normal']); wall.data.materials.append(wm)
bpy.ops.object.light_add(type='AREA',location=(-0.8,-0.9,0.7)); k=bpy.context.object; k.data.size=0.7; k.data.energy=55
k.rotation_euler=(mathutils.Vector((0,0,0))-k.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(0.9,-1.0,0.2)); f=bpy.context.object; f.data.size=1.2; f.data.energy=14
f.rotation_euler=(mathutils.Vector((0,0,0))-f.location).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.87,0.83,1); wd.node_tree.nodes['Background'].inputs[1].default_value=0.12
bpy.ops.object.camera_add(location=(0,-1.3,0.0)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=50; cam.rotation_euler=(math.pi/2,0,0)
def setc(m,key,c): m.node_tree.nodes[key].outputs[0].default_value=(*c,1)
def go(p): sc.render.filepath=p; bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format='PNG'
for cname,c in (COLS_ENV if not ONLYWRAP else ()):
    for m in (fab,plain): setc(m,'ALB',c); setc(m,'PRC',c)
    setc(fab,'PRC',(0.8,0.8,0.78)); border(True); go(f'{OUT}_{cname}_pw.png')
    setc(fab,'PRC',(0,0,0)); go(f'{OUT}_{cname}_pb.png'); border(False)
    setc(fab,'PRC',c); go(f'{OUT}_{cname}_plain.png')
# wrap pass
blk=bpy.data.materials.new('blk'); blk.use_nodes=True; bn=blk.node_tree.nodes; bn.remove(bn['Principled BSDF']); e=bn.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); blk.node_tree.links.new(e.outputs[0],bn['Material Output'].inputs[0])
nt=fab.node_tree; e2=nt.nodes.new('ShaderNodeEmission'); cmb=nt.nodes.new('ShaderNodeCombineXYZ'); sp=nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(nt.nodes['UV'].outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[0],cmb.inputs[0]); nt.links.new(sp.outputs[1],cmb.inputs[1]); cmb.inputs[2].default_value=1
nt.links.new(cmb.outputs[0],e2.inputs[0]); nt.links.new(e2.outputs[0],nt.nodes['Material Output'].inputs[0])
for o in sc.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            if s.material!=fab: s.material=blk
wd.node_tree.nodes['Background'].inputs[1].default_value=0
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.view_settings.view_transform='Standard'
sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; go(f'{OUT}_wrap.exr'); print('done')
