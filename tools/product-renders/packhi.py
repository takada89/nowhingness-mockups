import json, os
from PIL import Image
K=1.6; SRC='/home/user/work/r3d/rooms/hi'; OUT='/mnt/project-files/mockup-maker/products'
meta=json.load(open(f'{OUT}/meta.json'))
for ln in open('/home/user/work/r3d/rooms/runhi.log'):
    t=ln.split()
    if len(t)!=3: continue
    room,o,reg=t; name=f'{room}_{o}'; x0,y0,x1,y1=map(int,reg.split(','))
    if not all(os.path.exists(f'{SRC}/{name}_{c}_pw.png') for c in ('black','white','oak')): print('skip',name); continue
    for c in ('black','white','oak'):
        Image.open(f'{SRC}/{name}_{c}_pw.png').convert('RGB').crop((x0,y0,x1,y1)).save(f'{OUT}/{name}_{c}_hi.jpg',quality=88,optimize=True,progressive=True)
    meta[name]['hi']=[round(x0/K,2),round(y0/K,2),round((x1-x0)/K,2),round((y1-y0)/K,2)]
    print(name,meta[name]['hi'])
json.dump(meta,open(f'{OUT}/meta.json','w'))
