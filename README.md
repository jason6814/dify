JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

P1=$(pgrep -f 'updateTodayPR' | head -n 1)
P2=$(pgrep -f 'ftpmainV2' | head -n 1)
echo "updateTodayPR PID=$P1 ; ftpmainV2 PID=$P2"

for i in $(seq 1 10); do
  echo "===== $(date '+%F %T')  $(free -m | awk 'NR==2{printf "used=%s MiB  available=%s MiB",$3,$7}') ====="
  for pair in "updateTodayPR:$P1" "ftpmainV2:$P2"; do
    name=${pair%%:*}; p=${pair#*:}
    if [ -z "$p" ] || [ ! -d "/proc/$p" ]; then
      echo "  $name : no process (可能已死／重啟)"
      continue
    fi
    RSS=$(ps -o rss= -p "$p" | tr -d ' ')
    S=$($JSTAT -gcutil "$p" 1000 1 | tail -n 1)
    O=$(printf '%s\n' "$S" | awk '{print $4}')
    FGC=$(printf '%s\n' "$S" | awk '{print $9}')
    H=$($JCMD "$p" GC.heap_info 2>/dev/null | grep -m1 'garbage-first heap')
    echo "  $name PID=$p  RSS=${RSS}KiB  OLD=$O%  FGC=$FGC"
    echo "     $H"
  done
  [ "$i" -lt 10 ] && sleep 30
done
