#!/usr/bin/env bash
# Read-only UAT memory attribution sampler.
# Run as root, preferably after a UAT restart so sampling starts from a clean baseline.
#
# Usage:
#   nohup bash /tmp/uat-mem-attrib.sh 1800 48 >/var/tmp/uat-mem-attrib.nohup 2>&1 &
#   arg1 = interval seconds (default 1800 = 30 minutes)
#   arg2 = number of samples (default 48 = 24 hours; use 192 for 96 hours)
#
# Output:
#   /var/tmp/uat-mem-attrib-<timestamp>/sums.csv    host memory + java RSS/PSS sums
#   /var/tmp/uat-mem-attrib-<timestamp>/java.csv    per-JVM RSS/PSS, jstat, heap used/total
#   /var/tmp/uat-mem-attrib-<timestamp>/snapshot_*.txt   free -m, meminfo, jcmd -l, top 30
#   /var/tmp/uat-mem-attrib.latest                  path to the latest output directory
export LC_ALL=C

INTERVAL=${1:-1800}
SAMPLES=${2:-48}
JCMD=${JCMD:-/usr/local/bisheng-jdk-21.0.12/bin/jcmd}
JSTAT=${JSTAT:-/usr/local/bisheng-jdk-21.0.12/bin/jstat}
OUT=${OUT:-/var/tmp/uat-mem-attrib-$(date +%Y%m%d-%H%M%S)}

if [ "$(id -u)" != "0" ]; then
  echo "Please run as root." >&2
  exit 1
fi
if [ ! -x "$JCMD" ] || [ ! -x "$JSTAT" ]; then
  echo "jcmd/jstat not found at $JCMD / $JSTAT" >&2
  exit 1
fi

mkdir -p "$OUT" || exit 1
echo "$OUT" > /var/tmp/uat-mem-attrib.latest

echo "time,pid,java_class,rss_kb,pss_kb,old_pct,ygc,fgc,gct_s,heap_used_kb,heap_total_kb" > "$OUT/java.csv"
echo "time,mem_total_mb,mem_used_mb,mem_available_mb,buff_cache_mb,java_rss_kb,java_pss_kb" > "$OUT/sums.csv"

echo "OUT=$OUT interval=${INTERVAL}s samples=$SAMPLES" | tee "$OUT/run.log"

for i in $(seq 1 "$SAMPLES"); do
  TS=$(date '+%Y-%m-%d %H:%M:%S')
  FTS=$(date '+%Y%m%d-%H%M%S')
  SNAP="$OUT/snapshot_${i}_${FTS}.txt"

  {
    echo "=== sample=$i time=$TS ==="
    uptime
    free -m
    grep -E '^(MemTotal|MemFree|MemAvailable|Buffers|Cached|SReclaimable|SUnreclaim|Shmem|Slab|PageTables|KernelStack):' /proc/meminfo
    echo '--- jcmd -l ---'
    "$JCMD" -l 2>/dev/null
    echo '--- top 30 processes by RSS ---'
    ps -eo pid,ppid,user,rss,%mem,etimes,args --sort=-rss | head -n 30 | cut -c1-240
  } > "$SNAP"

  MAP=$("$JCMD" -l 2>/dev/null | awk '$1 ~ /^[0-9]+$/ {print $1"|"$2}')
  RSS_SUM=0
  PSS_SUM=0

  for p in $(pgrep -x java); do
    name=$(printf '%s\n' "$MAP" | awk -F'|' -v p="$p" '$1==p {print $2; exit}')
    [ -z "$name" ] && name="unknown"

    rss=$(ps -o rss= -p "$p" 2>/dev/null | tr -d ' ')
    rss=${rss:-0}
    pss=$(awk '/^Pss:/{print $2}' "/proc/$p/smaps_rollup" 2>/dev/null)
    pss=${pss:-0}

    line=$("$JSTAT" -gcutil "$p" 1000 1 2>/dev/null | tail -n 1)
    O=$(printf '%s\n' "$line" | awk '{print $4}')
    YGC=$(printf '%s\n' "$line" | awk '{print $7}')
    FGC=$(printf '%s\n' "$line" | awk '{print $9}')
    GCT=$(printf '%s\n' "$line" | awk '{print $13}')

    heap=$("$JCMD" "$p" GC.heap_info 2>/dev/null | grep -m1 'garbage-first heap')
    read -r hkused hktotal <<EOF
$(printf '%s\n' "$heap" | awk '{for(i=1;i<=NF;i++){if($i=="total"){t=$(i+1);gsub(/[^0-9]/,"",t)} if($i=="used"){u=$(i+1);gsub(/[^0-9]/,"",u)}} print u, t}')
EOF
    hkused=${hkused:-0}
    hktotal=${hktotal:-0}

    echo "$TS,$p,$name,$rss,$pss,${O:-},${YGC:-},${FGC:-},${GCT:-},$hkused,$hktotal" >> "$OUT/java.csv"
    RSS_SUM=$(( RSS_SUM + rss ))
    PSS_SUM=$(( PSS_SUM + pss ))

    {
      echo "--- $name PID $p RSS=${rss}kB PSS=${pss}kB old=${O:-}% YGC=${YGC:-} FGC=${FGC:-} GCT=${GCT:-}s heapUsed=${hkused}kB heapTotal=${hktotal}kB ---"
      echo "    $heap"
    } >> "$SNAP"
  done

  free -m | awk -v ts="$TS" -v rs="$RSS_SUM" -v ps="$PSS_SUM" \
    'NR==2{printf "%s,%s,%s,%s,%s,%s,%s\n", ts,$2,$3,$7,$6,rs,ps}' >> "$OUT/sums.csv"

  echo "[$TS] sample $i/$SAMPLES done; java rss=${RSS_SUM}kB pss=${PSS_SUM}kB" | tee -a "$OUT/run.log"
  [ "$i" -lt "$SAMPLES" ] && sleep "$INTERVAL"
done
echo "DONE OUT=$OUT" | tee -a "$OUT/run.log"
