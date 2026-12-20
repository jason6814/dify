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
from collections import defaultdict

base = open('/var/tmp/uat-mem-attrib.latest').read().strip()
sums = list(csv.DictReader(open(base + '/sums.csv')))
rows = list(csv.DictReader(open(base + '/java.csv')))

pids = []
progs = {}
for r in rows:
    p = r['pid']
    if p not in progs:
        progs[p] = r['java_class']
        pids.append(p)

by = defaultdict(dict)
for r in rows:
    by[r['time']][r['pid']] = r

times = sorted(by)
a, b = sums[0], sums[-1]
tot = float(b['mem_total_mb'])
av = float(b['mem_available_mb'])

lines = []
lines.append('# UAT — Java 程式 RSS 時間序列（最新）')
lines.append('')
lines.append(f'- **來源**：`{base}/java.csv`')
lines.append(f'- **samples**：{len(sums)}')
lines.append(f"- **first**：{sums[0]['time']}")
lines.append(f"- **last**：{sums[-1]['time']}")
lines.append('- **單位**：RSS（MiB）= `rss_kb ÷ 1024`，四捨五入至 1 位小數')
lines.append('')
lines.append('## 最新 summary（first → last）')
lines.append('')
lines.append(f"- used：{a['mem_used_mb']} → {b['mem_used_mb']} MiB（{int(b['mem_used_mb'])-int(a['mem_used_mb']):+d}）")
lines.append(f"- available：{a['mem_available_mb']} → {b['mem_available_mb']} MiB（{int(b['mem_available_mb'])-int(a['mem_available_mb']):+d}）")
lines.append(f"- Java PSS：{float(a['java_pss_kb'])/1024:.1f} → {float(b['java_pss_kb'])/1024:.1f} MiB（{(float(b['java_pss_kb'])-float(a['java_pss_kb']))/1024:+.1f}）")
lines.append(f'- 最新 Memory Usage（約）：**{(tot-av)/tot*100:.2f}%**')
lines.append('')
lines.append('## 最新 per-JVM（first → last）')
lines.append('')
lines.append('| 程式 | PID | first RSS MiB | last RSS MiB | ΔRSS MiB | first Old% | last Old% |')
lines.append('|---|---:|---:|---:|---:|---:|---:|')
for p in pids:
    rs = [r for r in rows if r['pid'] == p]
    f, l = rs[0], rs[-1]
    nm = progs[p].split('.')[-1]
    dr = (float(l['rss_kb']) - float(f['rss_kb'])) / 1024
    lines.append(f"| {nm} | {p} | {float(f['rss_kb'])/1024:.1f} | {float(l['rss_kb'])/1024:.1f} | {dr:+.1f} | {f['old_pct']} | {l['old_pct']} |")

lines.append('')
lines.append('## RSS 時間序列（MiB）')
lines.append('')
header = ['時間'] + [f"{progs[p].split('.')[-1]} ({p})" for p in pids]
lines.append('| ' + ' | '.join(header) + ' |')
lines.append('|' + '|'.join(['---'] * len(header)) + '|')
for t in times:
    vals = []
    for p in pids:
        r = by[t].get(p)
        vals.append(f"{float(r['rss_kb'])/1024:.1f}" if r else '')
    lines.append('| ' + t + ' | ' + ' | '.join(vals) + ' |')

lines.append('')
lines.append('> 空白格 = 該 process 在那個時點未出現。後期新增的 `genRSS` 會在後段 sample 才有數。')

out = '/var/tmp/uat-java-rss-timeseries-latest.md'
open(out, 'w').write('\n'.join(lines) + '\n')
print('WROTE', out)
print('samples=', len(sums), 'first=', sums[0]['time'], 'last=', sums[-1]['time'])
print('rows=', len(times), 'programs=', len(pids))
PY
P=$(/usr/local/bisheng-jdk-21.0.12/bin/jcmd -l | awk '$2=="com.bes.enterprise.startup.ASMain" {print $1; exit}')
echo "ASMain PID=$P"
ps -o pid,rss,%mem,etimes -p "$P"
$JSTAT -gcutil "$P" 1000 3
$JCMD "$P" GC.heap_info | head -n 10
