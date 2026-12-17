cd /home/user/work/r3d; B=../bl3.13/bin/python
grep -E "^(living|gallery) [pls] " rooms/run.log | while read room o BBOX FBOX; do
  export BBOX FBOX CROPONLY=1 EXPO=$([ $room = gallery ] && echo -4.1 || echo -3.5)
  mkdir -p rooms/oak; $B room.py 2400 64 $room $o oak rooms/oak/${room}_$o > rooms/oak/${room}_$o.log 2>&1
  cp rooms/oak/${room}_${o}_oak_pw.png rooms/oak/${room}_${o}_oak_pb.png rooms/final/; echo $room $o done
done; echo OAKDONE
