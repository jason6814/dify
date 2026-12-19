JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
P1=2801
P2=3537
OUT=/var/tmp/uat-memtest-$(date +%Y%m%d-%H%M%S)
mkdir -p "$OUT"

for i in 1 2 3 4; do
  echo "===== $(date '+%F %T') ====="
  free -m | awk 'NR==2{printf "MEM used=%s MiB available=%s MiB\n",$3,$7}'
  for item in "updateTodayPR:$P1" "ftpmainV2:$P2"; do
    name=${item%%:*}; p=${item#*:}
    echo "--- $name PID=$p ---"
    $JCMD "$p" GC.class_histogram > "$OUT/${name}_t${i}.hist"
    grep -Ei 'com\.mysql\.cj\.jdbc\.Driver|DriverInfo' "$OUT/${name}_t${i}.hist" | head -n 5
  done
  [ "$i" -lt 4 ] && sleep 60
done
echo "OUT=$OUT"
