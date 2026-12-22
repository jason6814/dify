#!/usr/bin/env bash
# UAT memory-attribution sampler — one-shot, for cron (every 30 minutes, no end date).
# Derived from uat-mem-attrib.sh. It runs once and exits; the cron schedule provides the interval.
#
# Install on UAT active/standby interface nodes as root:
#   install -m 0755 uat-mem-attrib-once.sh /usr/local/sbin/uat-mem-attrib-once.sh
#
# Cron (/etc/cron.d/uat-mem-attrib):
#   SHELL=/bin/bash
#   PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
#   */30 * * * * root /usr/local/sbin/uat-mem-attrib-once.sh >> /var/tmp/uat-mem-attrib-cron.log 2>&1
#
# Output (per host; hostname is part of the directory):
#   /var/tmp/uat-mem-attrib-continuous-<host>/sums.csv
#   /var/tmp/uat-mem-attrib-continuous-<host>/java.csv
#   /var/tmp/uat-mem-attrib-continuous-<host>/snapshot_<timestamp>.txt
#   /var/tmp/uat-mem-attrib-continuous-<host>/run.log
export LC_ALL=C

JCMD=${JCMD:-/usr/local/bisheng-jdk-21.0.12/bin/jcmd}
JSTAT=${JSTAT:-/usr/local/bisheng-jdk-21.0.12/bin/jstat}
HOST=$(hostname -s)
OUT=${OUT:-/var/tmp/uat-mem-attrib-continuous-${HOST}}
LOCK=${LOCK:-/var/tmp/uat-mem-attrib-continuous-${HOST}.lock}

if [ "$(id -u)" != "0" ]; then
  echo "Please run as root." >&2
  exit 1
fi
if [ ! -x "$JCMD" ] || [ ! -x "$JSTAT" ]; then
  echo "jcmd/jstat not found at $JCMD / $JSTAT" >&2
  exit 1
fi

mkdir -p "$OUT" || exit 1

# Prevent overlapping runs (two cron invocations or a manual run).
if command -v flock >/dev/null 2>&1; then
  exec 9>"$LOCK"
  flock -n 9 || { echo "$(date '+%F %T') previous sampler still running; skip"; exit 0; }
fi

# Create headers only once; subsequent runs append.
if [ ! -s "$OUT/java.csv" ]; then
  echo "time,pid,java_class,rss_kb,pss_kb,old_pct,ygc,fgc,gct_s,heap_used_kb,heap_total_kb" > "$OUT/java.csv"
fi
if [ ! -s "$OUT/sums.csv" ]; then
  echo "time,mem_total_mb,mem_used_mb,mem_available_mb,buff_cache_mb,java_rss_kb,java_pss_kb" > "$OUT/sums.csv"
fi

TS=$(date '+%Y-%m-%d %H:%M:%S')
FTS=$(date '+%Y%m%d-%H%M%S')
SNAP="$OUT/snapshot_${FTS}.txt"

{
  echo "=== time=$TS host=$HOST ==="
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

echo "[$TS] sample done; java rss=${RSS_SUM}kB pss=${PSS_SUM}kB -> $OUT" >> "$OUT/run.log"
echo "[$TS] sample done; java rss=${RSS_SUM}kB pss=${PSS_SUM}kB"
