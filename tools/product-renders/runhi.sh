cd /home/user/work/r3d; B=../bl3.13/bin/python; K=1.6
mkdir -p rooms/hi
for room in living gallery; do export EXPO=$([ $room = gallery ] && echo -4.1 || echo -3.5); for o in ${ORIENTS:-p l s}; do
  FB=$(grep "^$room $o " rooms/run.log | tail -1 | cut -d' ' -f4)
  REG=$(python3 -c "
x0,y0,x1,y1=map(int,'$FB'.split(',')); cx,cy=(x0+x1)/2,(y0+y1)/2; h=0.6*max(x1-x0,y1-y0)
c=lambda v:max(0,min(2400,int(round(v))))
print(','.join(str(int(c(v)*$K)) for v in (cx-h,cy-h,cx+h,cy+h)))")
  echo $room $o $REG
  t=$(date +%s); CROPONLY=1 NOPB=1 NOWRAP=1 BBOX=$REG FBOX=$REG $B room.py 3840 32 $room $o black,white,oak rooms/hi/${room}_$o > rooms/hi/${room}_$o.log 2>&1; echo took $(( $(date +%s)-t ))s
done; done
echo HIDONE
