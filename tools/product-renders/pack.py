import OpenEXR, numpy as np, json, sys, os
from PIL import Image
SRC=sys.argv[1] if len(sys.argv)>1 else 'final'; OUT=sys.argv[2] if len(sys.argv)>2 else '/mnt/project-files/mockup-maker/products'; os.makedirs(OUT,exist_ok=True)
P={'mug':{'colours':['white'],'galb':{'white':[0.86,0.86,0.85]},'albW':[0.86,0.86,0.85],'norm':lambda x:((x[...,0]+np.pi)/(2*np.pi),x[...,1]/0.1),'box':None},
   'shirt':{'colours':['white','black','grey','navy','sand'],'galb':{'white':[0.82,0.82,0.8],'black':[0.008,0.008,0.009],'grey':[0.3,0.3,0.3],'navy':[0.022,0.03,0.07],'sand':[0.5,0.42,0.3]},'albW':[0.82,0.82,0.8],'norm':lambda x:(x[...,0],x[...,1]),'box':(0.27,0.73,0.27,0.84)},
   'hoodie':{'colours':['white','black','grey','navy','sand'],'galb':{'white':[0.82,0.82,0.8],'black':[0.008,0.008,0.009],'grey':[0.3,0.3,0.3],'navy':[0.022,0.03,0.07],'sand':[0.5,0.42,0.3]},'albW':[0.82,0.82,0.8],'norm':lambda x:(x[...,0],x[...,1]),'box':(0.3,0.7,0.43,0.79)},
   'case':{'colours':['black','white'],'galb':{'black':[0.012,0.012,0.013],'white':[0.8,0.8,0.78]},'albW':[0.8,0.8,0.78],'norm':lambda x:(x[...,0],x[...,1]),'box':None},
   'tote':{'colours':['natural','black','navy','sage'],'galb':{'natural':[0.62,0.55,0.42],'black':[0.012,0.012,0.013],'navy':[0.03,0.04,0.09],'sage':[0.3,0.36,0.28]},'albW':[0.8,0.8,0.78],'norm':lambda x:(x[...,0],x[...,1]),'box':(0.08,0.92,0.06,0.84)}}
import glob
try: meta=json.load(open(f'{OUT}/meta.json'))
except Exception: meta={}
for name,p in P.items():
    if not all(os.path.exists(f'{SRC}/{name}_{c}_{k}.png') for c in p['colours'] for k in ('pw','pb')): print('skip',name); continue
    x=list(OpenEXR.File(f'{SRC}/{name}_wrap.exr').channels().values())[0].pixels
    u,v=p['norm'](x); m=x[...,2]>0.5
    if p['box']: a,b,c,d=p['box']; m&=(u>a)&(u<b)&(v>c)&(v<d)
    ys,xs=np.where(m); x0,x1,y0,y1=max(0,xs.min()-2),xs.max()+3,max(0,ys.min()-2),ys.max()+3
    U=np.clip(np.round(u*4094)+1,1,4095).astype(np.uint16); V=np.clip(np.round(v*4094)+1,1,4095).astype(np.uint16)
    U[~m]=0; V[~m]=0
    rgb=np.stack([(U>>4).astype(np.uint8),(((U&15)<<4)|(V>>8)).astype(np.uint8),(V&255).astype(np.uint8)],-1)[y0:y1,x0:x1]
    Image.fromarray(rgb).save(f'{OUT}/{name}_map.png',optimize=True)
    for c in p['colours']:
        plain=f'{SRC}/{name}_{c}_plain.png'; plain=plain if os.path.exists(plain) else f'{SRC}/{name}_{c}_pw.png'
        Image.open(plain).convert('RGB').save(f'{OUT}/{name}_{c}.jpg',quality=88,optimize=True,progressive=True)
        Image.open(f'{SRC}/{name}_{c}_pw.png').convert('RGB').crop((x0,y0,x1,y1)).save(f'{OUT}/{name}_{c}_w.jpg',quality=92,optimize=True)
        Image.open(f'{SRC}/{name}_{c}_pb.png').convert('RGB').crop((x0,y0,x1,y1)).save(f'{OUT}/{name}_{c}_k.jpg',quality=92,optimize=True)
    meta[name]={'size':x.shape[1],'box':[int(x0),int(y0),int(x1-x0),int(y1-y0)],'albW':p['albW'],'colours':p['colours'],'galb':p['galb']}
    print(name,meta[name])
json.dump(meta,open(f'{OUT}/meta.json','w'))
