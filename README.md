JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

for p in 1240819 1544 3629; do
  echo "================ PID $p ================"
  $JSTAT -gcutil $p 1000 3
  echo
  $JCMD $p GC.heap_info | head -n 15
  echo
  $JCMD $p VM.flags | tr ' ' '\n' | grep -E 'MaxHeapSize|InitialHeapSize'
  echo
done
