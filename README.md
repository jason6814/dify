明白：**只裝在 UAT INT01，INT02 不裝、不跑**；script 位置跟你上次一樣放 `/tmp`。

[uat-mem-attrib-once.sh](C:/Projects/ISD/Doc/_agent/work/2026-12-19-gnmisprdint01-memory-triage/uat-mem-attrib-once.sh)

## 1. 在 INT01 放到 `/tmp`

將上面個 script upload 去：

```text
/tmp/uat-mem-attrib.sh
```

權限：

```bash
chmod 755 /tmp/uat-mem-attrib.sh
```

如果係 Windows 上載後出現 CRLF：

```bash
sed -i 's/\r$//' /tmp/uat-mem-attrib.sh
```

## 2. 手動試跑一次

```bash
/tmp/uat-mem-attrib.sh
OUT=/var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01
tail -n 3 "$OUT/sums.csv"
head -n 2 "$OUT/java.csv"
```

應該見到 `sums.csv` 多一行，之後 cron 每次都會 append。

## 3. 只在 INT01 設定 cron

```bash
cat >/etc/cron.d/uat-mem-attrib <<'EOF'
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
*/30 * * * * root /bin/bash /tmp/uat-mem-attrib.sh >> /var/tmp/uat-mem-attrib-cron.log 2>&1
EOF
chmod 644 /etc/cron.d/uat-mem-attrib
```

呢個會由即刻起，每小時 **:00** 同 **:30** 各跑一次，無結束日期。

## 4. 驗證

```bash
systemctl is-active crond
cat /etc/cron.d/uat-mem-attrib
tail -n 3 /var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01/sums.csv
tail -n 5 /var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01/run.log
```

## 5. 要停止

```bash
rm -f /etc/cron.d/uat-mem-attrib
```

**注意：** 因為你指定只在 INT01 跑，一旦 INT01 reboot／failover 去 INT02，monitor 亦會停；呢個係你要求嘅範圍。INT02 唔需要裝 cron。
