import OpenEXR,numpy as np,sys
x=list(OpenEXR.File(sys.argv[1]).channels().values())[0].pixels; m=x[...,2]>0.5
box=[float(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else None
if box: m&=(x[...,0]>box[0])&(x[...,0]<box[1])&(x[...,1]>box[2])&(x[...,1]<box[3])
ys,xs=np.where(m); print(f"{max(0,xs.min()-8)},{max(0,ys.min()-8)},{min(x.shape[1],xs.max()+9)},{min(x.shape[0],ys.max()+9)}")
