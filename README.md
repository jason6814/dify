**咁就不可以再把 `ASMain` 嘅增長歸因於「SOAP 壓測」——「正常 warm-up」呢個結論要收回，變成「未解釋、要再查」。**

不過要先分清楚：「冇人做 load test」唔等於完全冇正常 UAT traffic／背景呼叫；如果連正常 request 都係零，咁就更加要查。

## 現在要做的 UAT 檢查（只讀）

### 1. 再量一次 ASMain 現況（應該同 09:19 比較）

```bash
JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat
date
ps -o pid,rss=,%mem=,etimes= -p 4795
$JSTAT -gcutil 4795 1000 3
$JCMD 4795 GC.heap_info | head -n 10
```

- RSS / Old% / heap used 繼續升？定係已經穩定？

### 2. 做兩個時間點嘅 histogram 對比（隔 30–60 分鐘）

```bash
$JCMD 4795 GC.class_histogram > /var/tmp/axis2-h0.hist
# 等 30-60 分鐘後再跑
$JCMD 4795 GC.class_histogram > /var/tmp/axis2-h1.hist
```

然後比較：

```bash
python3 - <<'PY'
import re
def read(p):
    d={}
    for l in open(p):
        m=re.match(r'\s*\d+:\s+([\d,]+)\s+([\d,]+)\s+(.*)', l)
        if m:
            d[m.group(3).strip()] = (int(m.group(1).replace(',','')), int(m.group(2).replace(',','')))
    return d
a=read('/var/tmp/axis2-h0.hist'); b=read('/var/tmp/axis2-h1.hist')
for k in sorted(set(a)|set(b), key=lambda k: b.get(k,(0,0))[0]-a.get(k,(0,0))[0], reverse=True)[:25]:
    d=b.get(k,(0,0))[0]-a.get(k,(0,0))[0]
    print(f"{d:+10d}  {a.get(k,(0,0))[0]:8d} -> {b.get(k,(0,0))[0]:8d}  {k}")
PY
```

- 有 class 嘅 instance 數量一路升 → 有新增長／leak；記住嗰個 class。
- 全部平穩、RSS 平穩 → 可能真係一次過 warm-up；但要有至少幾個時點確認。

### 3. 驗證 UAT 真係冇 request 流量

```bash
ls -l /opt/bws/logs/access.log
wc -l /opt/bws/logs/access.log
tail -n 20 /opt/bws/logs/access.log
```

+ Cloud Eye CPU / Load Avg 對比同時段（之前 09:19 CPU 0%、load 好低）。如果 request log 一直冇增加而 heap 仍升，更加唔似一般流量。

### 4. 留意

- `GC.class_histogram` 會 full GC，UAT 冇問題；FGC 會因為你嘅 diagnostic 增加，唔好當成 app 自己嘅。
- **Manufacturer 之前 Production `axis2` 一直 ~1.24 GiB、Old 17.75%、FGC 6、RSS 穩定——正常。**
- UAT ASMain 而家 RSS **1.05 GiB、Old 41.6%、heap used 46%** — 未到 Production 水平，但 15.5 個鐘仍升，既然冇 load test，就要當「未解釋嘅增長」继续查。

**結論：冇 SOAP load test → 不可話係 traffic 或 normal warm-up；要做上面 histogram 對比，睇係咪另一個 slow accumulation；未證實之前唔好當 ASMain 正常。**
