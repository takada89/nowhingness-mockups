import bpy, bmesh, math, sys, mathutils, random
import os
COLS_ENV=tuple((k,tuple(float(x) for x in v.split(','))) for k,v in (p.split(':') for p in os.environ['COLS'].split(';'))) if os.environ.get('COLS') else (('white',(0.82,0.82,0.8)),('black',(0.008,0.008,0.009)))
BBOX=os.environ.get('BBOX'); ONLYWRAP=os.environ.get('ONLYWRAP')
def border(on):
    sc=bpy.context.scene; sc.render.use_border=bool(on and BBOX); sc.render.use_crop_to_border=False
    if on and BBOX:
        x0,y0,x1,y1=[int(v) for v in BBOX.split(',')]; R=sc.render.resolution_x
        sc.render.border_min_x=x0/R; sc.render.border_max_x=x1/R; sc.render.border_min_y=1-y1/R; sc.render.border_max_y=1-y0/R

RES=int(sys.argv[-3]); SAMPLES=int(sys.argv[-2]); OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-0.25
Wd=0.56   # shirt width across the sleeves, metres
def qb(p0,p1,p2,n=24): return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/n for i in range(1,n+1)]]
def cb(p0,p1,p2,p3,n=32): return [(((1-t)**3)*p0[0]+3*((1-t)**2)*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],((1-t)**3)*p0[1]+3*((1-t)**2)*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in [i/n for i in range(1,n+1)]]
def outline(neck_drop):
    # a size M hoodie laid flat, sleeves folded down along the body, metres, y down from the neck point
    P=[(-0.085,0.0)]
    P+=qb(P[-1],(-0.15,0.016),(-0.225,0.05))                  # shoulder
    P+=cb(P[-1],(-0.30,0.10),(-0.37,0.30),(-0.395,0.52))      # sleeve outer
    P+=qb(P[-1],(-0.36,0.56),(-0.318,0.565),12)               # cuff
    P+=cb(P[-1],(-0.31,0.44),(-0.285,0.32),(-0.262,0.25),20)  # sleeve inner up to the underarm
    P+=cb(P[-1],(-0.27,0.42),(-0.262,0.58),(-0.255,0.70))     # side
    P+=qb(P[-1],(0,0.712),(0.255,0.70),40)                    # hem
    P+=cb(P[-1],(0.262,0.58),(0.27,0.42),(0.262,0.25))
    P+=cb(P[-1],(0.285,0.32),(0.31,0.44),(0.318,0.565),20); P+=qb(P[-1],(0.36,0.56),(0.395,0.52),12)
    P+=cb(P[-1],(0.37,0.30),(0.30,0.10),(0.225,0.05)); P+=qb(P[-1],(0.15,0.016),(0.085,0.0))
    P+=cb(P[-1],(0.06,neck_drop),(-0.06,neck_drop),(-0.085,0.0))[:-1]
    return [(x,-(y-0.36)) for x,y in P]
def hood_outline():
    # the hood lying flat behind the neck
    P=[(-0.115,0.03)]
    P+=cb(P[-1],(-0.165,-0.03),(-0.16,-0.17),(-0.1,-0.19)); P+=qb(P[-1],(0,-0.205),(0.1,-0.19),16)
    P+=cb(P[-1],(0.16,-0.17),(0.165,-0.03),(0.115,0.03))
    P+=qb(P[-1],(0,0.07),(-0.12,0.03),20)[:-1]
    return [(x,-(y-0.36)) for x,y in P]
def pocket_outline():
    P=[(-0.15,0.46),(0.15,0.46)]
    P+=qb(P[-1],(0.17,0.47),(0.2,0.6),10); P+=[(0.2,0.63)]; P+=qb(P[-1],(0,0.632),(-0.2,0.63),20); P+=[(-0.2,0.6)]
    P+=qb(P[-1],(-0.17,0.47),(-0.15,0.46),10)[:-1]
    return [(x,-(y-0.36)) for x,y in P]
def inside(pt,poly):
    x,y=pt; c=False; j=len(poly)-1
    for i in range(len(poly)):
        xi,yi=poly[i]; xj,yj=poly[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi+1e-12)+xi: c=not c
        j=i
    return c
def nearest_on(pt,poly):
    best=None; bd=9
    for i in range(len(poly)):
        a=poly[i]; b=poly[(i+1)%len(poly)]; vx,vy=b[0]-a[0],b[1]-a[1]; L=vx*vx+vy*vy or 1e-12
        t=max(0,min(1,((pt[0]-a[0])*vx+(pt[1]-a[1])*vy)/L)); q=(a[0]+vx*t,a[1]+vy*t); d=(q[0]-pt[0])**2+(q[1]-pt[1])**2
        if d<bd: bd=d; best=q
    return best
random.seed(4)
folds=[(-0.25,0.24,-0.12,0.40,0.02,-0.9),(0.25,0.24,0.10,0.37,0.02,-0.8),(-0.22,0.44,0.18,0.38,0.045,0.5),(-0.24,0.6,0.02,0.55,0.03,-0.6),(0.0,0.66,0.24,0.62,0.028,0.5),
 (0.06,0.25,0.09,0.6,0.07,0.25),(-0.28,0.08,-0.35,0.2,0.018,0.6),(0.28,0.09,0.34,0.2,0.018,0.5),(-0.1,0.02,-0.2,0.07,0.018,0.45),(0.1,0.02,0.2,0.07,0.018,0.4),
 (-0.12,0.3,-0.06,0.33,0.1,0.25),(0.1,0.5,0.14,0.53,0.12,-0.2)]
for i in range(9):
    x=-0.2+random.random()*0.4; y=0.15+random.random()*0.5; an=(random.random()-0.5)*0.9; l=0.05+random.random()*0.09
    folds.append((x,y,x+math.cos(an)*l,y+math.sin(an)*l,0.008+random.random()*0.007,(1 if random.random()<0.5 else -1)*(0.25+random.random()*0.3)))
folds=[(a,-(b-0.36),c,-(d-0.36),w,amp) for a,b,c,d,w,amp in folds]
def height(x,y):
    h=0
    for x1,y1,x2,y2,w,a in folds:
        vx,vy=x2-x1,y2-y1; L=vx*vx+vy*vy; t=max(0,min(1,((x-x1)*vx+(y-y1)*vy)/L)); dx=x-(x1+vx*t); dy=y-(y1+vy*t)
        h+=a*w*0.55*math.sin(math.pi*(0.08+0.84*t))**0.7*math.exp(-(dx*dx+dy*dy)/(w*w))
    return h
def panel(name,neck,z0,step=0.0022,fold=True,clip=None,poly=None):
    import numpy as np
    from scipy.spatial import Delaunay
    poly=poly or outline(neck)
    if clip: poly=[p for p in poly]   # same outline; clip below keeps only part of it
    # boundary resampled evenly, interior on a jittered grid kept away from the edge
    P=np.array(poly+[poly[0]]); seg=np.hypot(*np.diff(P,axis=0).T); L=np.concatenate([[0],np.cumsum(seg)])
    bd=np.array([np.interp(t,L,P[:,0]) for t in np.arange(0,L[-1],step)]),np.array([np.interp(t,L,P[:,1]) for t in np.arange(0,L[-1],step)])
    bpts=np.stack(bd,1)
    xs=np.arange(P[:,0].min(),P[:,0].max(),step); ys=np.arange(P[:,1].min(),P[:,1].max(),step*0.866)
    rng=np.random.default_rng(1); ip=[]
    for j,y in enumerate(ys):
        for x in xs:
            q=(x+(step/2 if j%2 else 0),y)
            if inside(q,poly): ip.append(q)
    ip=np.array(ip); from scipy.spatial import cKDTree
    d,_=cKDTree(bpts).query(ip); ip=ip[d>step*0.6]
    pts=np.concatenate([bpts,ip]); tri=Delaunay(pts)
    if clip: keep_pt=lambda c: clip(c)
    else: keep_pt=lambda c: True
    bm=bmesh.new(); vs=[bm.verts.new((x,y,0)) for x,y in pts]
    for t in tri.simplices:
        c=pts[t].mean(0)
        if inside(tuple(c),poly) and keep_pt(c):
            e=[np.hypot(*(pts[t[i]]-pts[t[(i+1)%3]])) for i in range(3)]
            if max(e)<step*2.2: bm.faces.new([vs[i] for i in t])
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    uv=bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops:
            co=lp.vert.co; lp[uv].uv=((co.x+0.42)/0.84,(co.y+0.42)/0.84)
    for v in bm.verts: v.co.z=z0+(height(v.co.x,v.co.y)+0.004 if fold else 0)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    s=ob.modifiers.new('sol','SOLIDIFY'); s.thickness=0.0022; s.offset=-1; s.use_rim=True
    sm=ob.modifiers.new('smooth','SMOOTH'); sm.factor=0.5; sm.iterations=2
    return ob
front=panel('front',0.085,0.0,step=0.0065,fold=False); back=panel('back',0.0,-0.0028,step=0.006,fold=True,poly=hood_outline())
# cloth simulation: the front panel starts slightly lifted in soft hills and a little larger than it wants to be,
# then settles on the back panel and the table, which gives natural wrinkles
random.seed(9); hills=[(random.uniform(-0.3,0.3),random.uniform(-0.32,0.3),random.uniform(0.08,0.16),random.uniform(0.003,0.01)) for _ in range(8)]
for v in front.data.vertices:
    x,y=v.co.x,v.co.y; v.co.z=0.012+sum(a*math.exp(-((x-hx)**2+(y-hy)**2)/(r*r)) for hx,hy,r,a in hills)
front.modifiers.clear()
cl=front.modifiers.new('cloth','CLOTH'); cs=cl.settings; cs.quality=8; cs.mass=0.15; cs.tension_stiffness=12; cs.compression_stiffness=12; cs.shear_stiffness=6; cs.bending_stiffness=0.05
cs.shrink_min=-0.03; cl.collision_settings.use_self_collision=True; cl.collision_settings.distance_min=0.0015; cl.collision_settings.self_distance_min=0.0015
back.modifiers.clear(); back.modifiers.new('col','COLLISION').settings.thickness_outer=0.001
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-0.0035)); _fl=bpy.context.object; _fl.modifiers.new('col','COLLISION').settings.thickness_outer=0.001
sc.frame_start=1; sc.frame_end=50
for fr in range(1,51): sc.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get(); ev=front.evaluated_get(dg); me2=bpy.data.meshes.new_from_object(ev)
import numpy as np
c0=np.array([v.co[:2] for v in front.data.vertices]); c1=np.array([v.co[:2] for v in me2.vertices]); sh=(c1-c0).mean(0) if len(c0)==len(c1) else np.zeros(2)
for v in me2.vertices: v.co.x-=sh[0]; v.co.y-=sh[1]   # undo any sliding so the front sits on the back panel
front.modifiers.clear(); old=front.data; front.data=me2; bpy.data.meshes.remove(old)
bpy.data.objects.remove(_fl)
for p in front.data.polygons: p.use_smooth=True
s1=front.modifiers.new('sol','SOLIDIFY'); s1.thickness=0.0022; s1.offset=-1
sd=front.modifiers.new('sub','SUBSURF'); sd.levels=1; sd.render_levels=2
sol=back.modifiers.new('sol','SOLIDIFY'); sol.thickness=0.0022; sol.offset=-1
# fabric: jersey knit bump + sheen; print area shown by the AOV of its UVs
def fabric(name,printable):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=n['Principled BSDF']
    b.inputs['Roughness'].default_value=0.9; b.inputs['Sheen Weight'].default_value=0.12; b.inputs['Sheen Roughness'].default_value=0.4
    alb=n.new('ShaderNodeRGB'); alb.name='ALB'; l.new(alb.outputs[0],b.inputs['Base Color'])
    w=n.new('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction='X'; w.inputs['Scale'].default_value=1100; w.inputs['Distortion'].default_value=0.3
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900
    mx=n.new('ShaderNodeMath'); mx.operation='ADD'; l.new(w.outputs['Fac'],mx.inputs[0]); l.new(nz.outputs['Fac'],mx.inputs[1])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.06; bp.inputs['Distance'].default_value=0.0004; l.new(mx.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    uvn=n.new('ShaderNodeUVMap'); uvn.name='UV'
    return m
fab=fabric('fab',True); inner=fabric('inner',False)
front.data.materials.append(fab); back.data.materials.append(fab)
# rib collar: a soft tube along the front neckline
neck=outline(0.085); pts=[p for p in neck[-33:]]+[neck[0]]
cu=bpy.data.curves.new('collar','CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.008; cu.bevel_resolution=4
sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
for i,(x,y) in enumerate(pts): sp.points[i].co=(x,y+0.003,0.004,1)
col=bpy.data.objects.new('collar',cu); sc.collection.objects.link(col); col.scale=(1,1,0.5); col.data.materials.append(inner)
from mathutils.bvhtree import BVHTree
_dg=bpy.context.evaluated_depsgraph_get(); _bv=BVHTree.FromObject(front,_dg)
def ztop(x,y):
    h=_bv.ray_cast((x,y,0.5),(0,0,-1)); return h[0].z if h[0] else 0.0
hs=bpy.data.curves.new('hseam','CURVE'); hs.dimensions='3D'; hs.bevel_depth=0.0016
sp4=hs.splines.new('POLY'); sp4.points.add(9)
for i in range(10): yy=-0.2+0.2*i/9; sp4.points[i].co=(0,-(yy-0.36),-0.0005,1)
o4=bpy.data.objects.new('hseam',hs); sc.collection.objects.link(o4); o4.data.materials.append(inner)
# drawstrings hanging from the neck, slightly curved
for sx in (-1,1):
    cu2=bpy.data.curves.new('cord','CURVE'); cu2.dimensions='3D'; cu2.bevel_depth=0.0028; cu2.bevel_resolution=3
    sp2=cu2.splines.new('POLY'); n2=24; sp2.points.add(n2-1)
    for i in range(n2):
        t=i/(n2-1); x=sx*(0.035+0.01*math.sin(t*2.6)); y=-(0.05+0.17*t-0.36); sp2.points[i].co=(x,y,ztop(x,y)+0.004,1)
    o2=bpy.data.objects.new('cord',cu2); sc.collection.objects.link(o2); o2.data.materials.append(inner)
# kangaroo pocket: its own panel lying on the settled front
pk=panel('pocket',0,0.0,step=0.006,fold=False,poly=pocket_outline())
pk.modifiers.clear()
for v in pk.data.vertices: v.co.z=ztop(v.co.x,v.co.y)+0.0026
for p_ in pk.data.polygons: p_.use_smooth=True
pk.modifiers.new('sol','SOLIDIFY').thickness=0.0018; pk.data.materials.append(fab)
# table: pale linen
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-0.0035)); t=bpy.context.object
tm=bpy.data.materials.new('linen'); tm.use_nodes=True; nt=tm.node_tree; n=nt.nodes; l=nt.links; tb=n['Principled BSDF']; tb.inputs['Roughness'].default_value=0.85
tb.inputs['Base Color'].default_value=(0.55,0.52,0.48,1); tb.inputs['Specular IOR Level'].default_value=0.15
nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=400; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.1; l.new(nz.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],tb.inputs['Normal'])
t.data.materials.append(tm); t.name='table'
bpy.ops.object.light_add(type='SUN',location=(-1.5,0.7,1.3)); k=bpy.context.object; k.data.angle=math.radians(12); k.data.energy=2.2
k.rotation_euler=(mathutils.Vector((0,0,0))-k.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(0.8,-0.6,0.9)); f=bpy.context.object; f.data.size=1.4; f.data.energy=12
f.rotation_euler=(mathutils.Vector((0,0,0))-f.location).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.88,0.85,1); wd.node_tree.nodes['Background'].inputs[1].default_value=0.12
bpy.ops.object.camera_add(location=(0,0.12,1.62)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=50
def setcol(m,c): m.node_tree.nodes['ALB'].outputs[0].default_value=(*c,1)
def emit_uv():
    blk=bpy.data.materials.new('blk'); blk.use_nodes=True; bn=blk.node_tree.nodes; bn.remove(bn['Principled BSDF']); e=bn.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); blk.node_tree.links.new(e.outputs[0],bn['Material Output'].inputs[0])
    nt=fab.node_tree; e2=nt.nodes.new('ShaderNodeEmission'); cmb=nt.nodes.new('ShaderNodeCombineXYZ'); sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes['UV'].outputs[0],sep.inputs[0]); nt.links.new(sep.outputs[0],cmb.inputs[0]); nt.links.new(sep.outputs[1],cmb.inputs[1]); cmb.inputs[2].default_value=1
    nt.links.new(cmb.outputs[0],e2.inputs[0]); nt.links.new(e2.outputs[0],nt.nodes['Material Output'].inputs[0])
    for o in sc.objects:
        if o.type in ('MESH','CURVE'):
            for sl in o.material_slots:
                if sl.material!=fab: sl.material=blk
    wd.node_tree.nodes['Background'].inputs[1].default_value=0
    sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.view_settings.view_transform='Standard'
    sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'
def go(path):
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format='PNG'
for cname,c in (COLS_ENV if not ONLYWRAP else ()):
    setcol(inner,tuple(v*0.8 for v in c))
    for pname,pc in (('pw',(0.82,0.82,0.8)),('pb',(0,0,0))):
        # print colour only inside the print rectangle: mix by UV box
        nt=fab.node_tree
        setcol(fab,c)
        if 'MIXP' not in nt.nodes:
            n=nt.nodes; l=nt.links; sep=n.new('ShaderNodeSeparateXYZ'); l.new(n['UV'].outputs[0],sep.inputs[0])
            def rng_(inp,lo,hi):
                a=n.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=lo; l.new(inp,a.inputs[0])
                b=n.new('ShaderNodeMath'); b.operation='LESS_THAN'; b.inputs[1].default_value=hi; l.new(inp,b.inputs[0])
                m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; l.new(a.outputs[0],m.inputs[0]); l.new(b.outputs[0],m.inputs[1]); return m.outputs[0]
            mu=rng_(sep.outputs[0],0.3,0.7); mv=rng_(sep.outputs[1],0.43,0.79)
            mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(mu,mm.inputs[0]); l.new(mv,mm.inputs[1])
            pr=n.new('ShaderNodeRGB'); pr.name='PRC'
            mix=n.new('ShaderNodeMix'); mix.name='MIXP'; mix.data_type='RGBA'; l.new(mm.outputs[0],mix.inputs['Factor']); l.new(n['ALB'].outputs[0],mix.inputs[6]); l.new(pr.outputs[0],mix.inputs[7])
            l.new(mix.outputs[2],n['Principled BSDF'].inputs['Base Color'])
        nt.nodes['PRC'].outputs[0].default_value=(*pc,1)
        border(True); go(f'{OUT}_{cname}_{pname}.png'); border(False)
    nt.nodes['PRC'].outputs[0].default_value=(*c,1); go(f'{OUT}_{cname}_plain.png')
emit_uv(); go(f'{OUT}_wrap.exr'); print('done')
