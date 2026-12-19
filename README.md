JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

for pat in updateTodayPR ftpmainV2; do
  p=$(pgrep -f "$pat" | head -n 1)
  echo "===== $pat  PID=$p ====="
  $JSTAT -gcutil "$p" 1000 3
  $JCMD "$p" GC.heap_info | head -n 6
  $JCMD "$p" VM.flags | tr ' ' '\n' | grep -E 'MaxHeapSize|InitialHeapSize'
done
