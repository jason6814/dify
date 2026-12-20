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


python3 - <<'PY' | tee /var/tmp/uat-final-summary.txt
import csv

base = open('/var/tmp/uat-mem-attrib.latest').read().strip()
print('OUT=', base)

sums = list(csv.DictReader(open(base + '/sums.csv')))
print('samples=', len(sums), ' first=', sums[0]['time'], ' last=', sums[-1]['time'])

print('\n--- last 5 sums ---')
for r in sums[-5:]:
    tot = float(r['mem_total_mb'])
    av = float(r['mem_available_mb'])
    print(f"{r['time']}  used={r['mem_used_mb']} MiB  available={r['mem_available_mb']} MiB  "
          f"MemoryUsage={(tot-av)/tot*100:.2f}%  "
          f"JavaPSS={float(r['java_pss_kb'])/1024:.1f} MiB")

a, b = sums[0], sums[-1]
print('\n--- overall first -> last ---')
print(f"used {a['mem_used_mb']} -> {b['mem_used_mb']} MiB  "
      f"({int(b['mem_used_mb'])-int(a['mem_used_mb']):+d})")
print(f"available {a['mem_available_mb']} -> {b['mem_available_mb']} MiB  "
      f"({int(b['mem_available_mb'])-int(a['mem_available_mb']):+d})")
print(f"JavaPSS {float(a['java_pss_kb'])/1024:.1f} -> {float(b['java_pss_kb'])/1024:.1f} MiB  "
      f"({(float(b['java_pss_kb'])-float(a['java_pss_kb']))/1024:+.1f})")

rows = list(csv.DictReader(open(base + '/java.csv')))
by = {}
for r in rows:
    by.setdefault(r['pid'], []).append(r)

first_total_pss = float(a['java_pss_kb'])
last_total_pss = float(b['java_pss_kb'])
total_dp = (last_total_pss - first_total_pss) / 1024

print('\n--- per-JVM: first -> last ---')
out = []
for pid, rs in by.items():
    f, l = rs[0], rs[-1]
    dp = (float(l['pss_kb']) - float(f['pss_kb'])) / 1024
    dr = (float(l['rss_kb']) - float(f['rss_kb'])) / 1024
    out.append((dp, dr, pid, l['java_class'],
                float(f['rss_kb'])/1024, float(l['rss_kb'])/1024,
                float(f['pss_kb'])/1024, float(l['pss_kb'])/1024,
                f['old_pct'], l['old_pct']))
for dp, dr, pid, cls, r0, r1, p0, p1, o0, o1 in sorted(out, reverse=True):
    share = (dp / total_dp * 100) if total_dp else 0
    print(f"{cls.split('.')[-1]:28s} pid {pid:6s} "
          f"RSS {r0:7.1f}->{r1:7.1f} MiB | dPSS {dp:+7.1f} MiB ({share:4.1f}%) | "
          f"PSS {p0:7.1f}->{p1:7.1f} MiB | Old {o0}->{o1}%")

if len(sums) > 1:
    prevts, lastts = sums[-2]['time'], sums[-1]['time']
    prev = {r['pid']: r for r in rows if r['time'] == prevts}
    print(f'\n--- last 30min delta: {prevts} -> {lastts} (PSS MiB) ---')
    res = []
    for r in rows:
        if r['time'] != lastts:
            continue
        q = prev.get(r['pid'])
        if q:
            res.append(((float(r['pss_kb'])-float(q['pss_kb']))/1024,
                        r['java_class'].split('.')[-1], r['pid']))
    for d, cls, pid in sorted(res, reverse=True):
        print(f"{cls:28s} pid {pid:6s} dPSS {d:+6.1f} MiB")
PY
P=$(/usr/local/bisheng-jdk-21.0.12/bin/jcmd -l | awk '$2=="com.bes.enterprise.startup.ASMain" {print $1; exit}')
echo "ASMain PID=$P"
ps -o pid,rss,%mem,etimes -p "$P"
$JSTAT -gcutil "$P" 1000 3
$JCMD "$P" GC.heap_info | head -n 10
