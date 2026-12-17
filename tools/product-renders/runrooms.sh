cd /home/user/work/r3d; B=../bl3.13/bin/python
mkdir -p rooms/final
for room in living gallery; do export EXPO=$([ $room = gallery ] && echo -4.1 || echo -3.5); for o in ${ORIENTS:-p l}; do
  unset BBOX FBOX; ONLYWRAP=1 $B room.py 2400 1 $room $o black rooms/final/${room}_$o > rooms/final/${room}_$o.log 2>&1
  read BBOX FBOX < <(python3 - rooms/final/${room}_${o}_wrap.exr $o <<'PY'
import OpenEXR,numpy as np,sys
x=list(OpenEXR.File(sys.argv[1]).channels().values())[0].pixels; m=x[...,2]>0.5; ys,xs=np.where(m)
x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); AW={'p':0.36,'l':0.45,'s':0.4}[sys.argv[2]]; ppm=(x1-x0)/AW; e=int((0.065+0.028+0.05)*ppm)
H=x.shape[0]; c=lambda v:max(0,min(H,int(v)))
print(f"{c(x0-8)},{c(y0-8)},{c(x1+9)},{c(y1+9)} {c(x0-e)},{c(y0-e)},{c(x1+e)},{c(y1+e+0.02*ppm)}")
PY
)
  export BBOX FBOX; echo $room $o $BBOX $FBOX
  $B room.py 2400 64 $room $o black,white,oak rooms/final/${room}_$o >> rooms/final/${room}_$o.log 2>&1
done; done
echo ROOMSDONE
