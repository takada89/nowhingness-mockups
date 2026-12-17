import OpenEXR, numpy as np, json, sys, os
from PIL import Image
SRC=sys.argv[1] if len(sys.argv)>1 else 'rooms/final'; OUT=sys.argv[2] if len(sys.argv)>2 else '/mnt/project-files/mockup-maker/products'
COLS=['black','white','oak']
try: meta=json.load(open(f'{OUT}/meta.json'))
except Exception: meta={}
for room in ('living','gallery'):
  for o in ('p','l','s'):
    name=f'{room}_{o}'; pre=f'{SRC}/{name}'
    if not all(os.path.exists(f'{pre}_{c}_{k}.png') for c in COLS for k in ('pw','pb')): print('skip',name); continue
    x=list(OpenEXR.File(f'{pre}_wrap.exr').channels().values())[0].pixels
    u,v=x[...,0],x[...,1]; m=x[...,2]>0.5
    ys,xs=np.where(m); x0,x1,y0,y1=max(0,xs.min()-2),xs.max()+3,max(0,ys.min()-2),ys.max()+3
    U=np.clip(np.round(u*4094)+1,1,4095).astype(np.uint16); V=np.clip(np.round(v*4094)+1,1,4095).astype(np.uint16); U[~m]=0; V[~m]=0
    rgb=np.stack([(U>>4).astype(np.uint8),(((U&15)<<4)|(V>>8)).astype(np.uint8),(V&255).astype(np.uint8)],-1)[y0:y1,x0:x1]
    Image.fromarray(rgb).save(f'{OUT}/{name}_map.png',optimize=True)
    full=Image.open(f'{pre}_{COLS[0]}_pw.png').convert('RGBA')
    FB=BX=None
    for ln in [l for f in ('run.log','run_s.log') if os.path.exists(f'{SRC}/../'+f) for l in open(f'{SRC}/../'+f)]:
        t=ln.split()
        if t[:2]==[room,o]: BX=tuple(map(int,t[2].split(','))); FB=tuple(map(int,t[3].split(',')))
    def paste(dst,src,b): d=dst.copy(); d.paste(src.crop(b),b[:2]); return d
    for c in COLS:
        pw=Image.open(f'{pre}_{c}_pw.png').convert('RGBA'); base=paste(full,pw,FB) if c!=COLS[0] else full
        pb=paste(base,Image.open(f'{pre}_{c}_pb.png').convert('RGBA'),BX)
        base.convert('RGB').save(f'{OUT}/{name}_{c}.jpg',quality=88,optimize=True,progressive=True)
        base.convert('RGB').crop((x0,y0,x1,y1)).save(f'{OUT}/{name}_{c}_w.jpg',quality=92,optimize=True)
        pb.convert('RGB').crop((x0,y0,x1,y1)).save(f'{OUT}/{name}_{c}_k.jpg',quality=92,optimize=True)
    meta[name]={'size':x.shape[1],'box':[int(x0),int(y0),int(x1-x0),int(y1-y0)],'albW':[0.85,0.85,0.83],'colours':COLS}
    print(name,meta[name])
json.dump(meta,open(f'{OUT}/meta.json','w'))
