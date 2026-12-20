JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat
JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd

for p in 2986 3157; do
  echo "===== PID $p ====="
  $JSTAT -gcutil $p 1000 5
  $JCMD $p GC.heap_info | head -n 10
  $JCMD $p GC.class_histogram | head -n 20
done
