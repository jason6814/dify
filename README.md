leak:
TOTAL=$(free -m | awk 'NR==2{print $2}')
ps -eo pid,rss=,args= | grep -E '[u]pdateTodayPR|[f]tpmainV2' | \
awk -v total="$TOTAL" '{
  printf "PID %s: %.1f MiB (%.2f%% of RAM)\n", $1, $2/1024, $2/1024/total*100;
  s += $2
} END {
  printf "TOTAL: %.1f MiB = %.2f GiB (%.2f%% of %d MiB RAM)\n", s/1024, s/1048576, s/1024/total*100, total
}'


top10:
ps -eo pid,user,rss,%mem,args --sort=-rss | head -n 11 | cut -c1-200

JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
$JCMD -l | while read -r p cls rest; do
  [ -d "/proc/$p" ] || continue
  rss=$(ps -o rss= -p "$p" | tr -d ' ')
  pm=$(ps -o %mem= -p "$p" | tr -d ' ')
  usr=$(ps -o user= -p "$p" | tr -d ' ')
  [ -n "$rss" ] && printf "%s %-10s %8.1f MiB %5s %s\n" "$p" "$usr" "$(awk -v r=$rss 'BEGIN{print r/1024}')" "$pm" "$cls"
done | sort -k3 -nr | head -n 15




OUT=$(cat /var/tmp/uat-mem-attrib.latest)
cut -d, -f2,3 "$OUT/java.csv" | sort -u



python3 - <<'PY'
import csv

base = open('/var/tmp/uat-mem-attrib.latest').read().strip()
rows = list(csv.DictReader(open(base + '/java.csv')))

progs = {}
for r in rows:
    if r['pid'] not in progs:
        progs[r['pid']] = r['java_class'].split('.')[-1]

labels = {p: f"{progs[p]} ({p})" for p in progs}

by = {}
for r in rows:
    by.setdefault(r['time'], {})[r['pid']] = float(r['rss_kb']) / 1024

times = sorted(by)
header = ['時間'] + [labels[p] for p in progs]
print('| ' + ' | '.join(header) + ' |')
print('|' + '|'.join(['---'] * len(header)) + '|')
for t in times:
    vals = [f"{by[t].get(p, float('nan')):.1f}" for p in progs]
    print('| ' + t + ' | ' + ' | '.join(vals) + ' |')

with open('/var/tmp/uat-mem-rss-pivot.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(header)
    for t in times:
        w.writerow([t] + [f"{by[t].get(p, '')}" for p in progs])

print()
print('rows =', len(times), ' CSV = /var/tmp/uat-mem-rss-pivot.csv')
PY









JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat
P=$(/usr/local/bisheng-jdk-21.0.12/bin/jcmd -l | awk '$2=="com.bes.enterprise.startup.ASMain" {print $1; exit}')
echo "ASMain PID=$P"
ps -o pid,rss,%mem,etimes -p "$P"
$JSTAT -gcutil "$P" 1000 3
$JCMD "$P" GC.heap_info | head -n 10
