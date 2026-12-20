python3 - <<'PY'
import csv, os, subprocess

base = open('/var/tmp/uat-mem-attrib.latest').read().strip()
print('OUT=', base)

sums = list(csv.DictReader(open(base + '/sums.csv')))
print('samples=', len(sums), ' first=', sums[0]['time'], ' last=', sums[-1]['time'])

print('\n--- last 5 sums ---')
for r in sums[-5:]:
    used = int(r['mem_used_mb']); avail = int(r['mem_available_mb'])
    print(f"{r['time']}  used={used} MiB  available={avail} MiB  "
          f"MemoryUsage={(7675-avail)/7675*100:.2f}%  "
          f"JavaPSS={float(r['java_pss_kb'])/1024:.1f} MiB")

a, b = sums[0], sums[-1]
print('\n--- overall first -> last ---')
print(f"used {int(a['mem_used_mb'])} -> {int(b['mem_used_mb'])} MiB  "
      f"({int(b['mem_used_mb'])-int(a['mem_used_mb']):+d})")
print(f"available {int(a['mem_available_mb'])} -> {int(b['mem_available_mb'])} MiB  "
      f"({int(b['mem_available_mb'])-int(a['mem_available_mb']):+d})")
print(f"JavaPSS {float(a['java_pss_kb'])/1024:.1f} -> {float(b['java_pss_kb'])/1024:.1f} MiB  "
      f"({(float(b['java_pss_kb'])-float(a['java_pss_kb']))/1024:+.1f})")

rows = list(csv.DictReader(open(base + '/java.csv')))
by = {}
for r in rows:
    by.setdefault(r['pid'], []).append(r)

print('\n--- per-JVM: first -> last ---')
out = []
for pid, rs in by.items():
    f, l = rs[0], rs[-1]
    dp = (float(l['pss_kb']) - float(f['pss_kb'])) / 1024
    dr = (float(l['rss_kb']) - float(f['rss_kb'])) / 1024
    out.append((dp, dr, pid, l['java_class'],
                float(f['rss_kb'])/1024, float(l['rss_kb'])/1024,
                f['old_pct'], l['old_pct']))
for dp, dr, pid, cls, r0, r1, o0, o1 in sorted(out, reverse=True):
    print(f"{cls.split('.')[-1]:28s} pid {pid:6s} "
          f"RSS {r0:7.1f}->{r1:7.1f} MiB | dPSS {dp:+7.1f} MiB | "
          f"Old {o0}->{o1}%")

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
