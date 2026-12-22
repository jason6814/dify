**而家已經見到目錄同 `sums.csv` 存在：**

```text
/var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01/
/var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01/sums.csv   (139 bytes, 15:59)
```

`hostname -s` = `ISDGNMTZINT01`，所以 script 寫入嘅路徑係正確。之前 `tail` 話冇檔，可能係路徑打錯字（或當時的命令時序）；唔使再懷疑。`OUT` 只係 shell 變數，冇 `export` 時 `env | grep '^OUT='` 見不到係正常。

現在直接睇：

```bash
OUT=/var/tmp/uat-mem-attrib-continuous-ISDGNMTZINT01
tail -n 3 "$OUT/sums.csv"
head -n 2 "$OUT/java.csv"
```

應該見到 `2026-12-22 15:59:31` 嗰行。

## 下一步：裝 cron（只喺 INT01）

```bash
cat >/etc/cron.d/uat-mem-attrib <<'EOF'
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
*/30 * * * * root /bin/bash /tmp/uat-mem-attrib.sh >> /var/tmp/uat-mem-attrib-cron.log 2>&1
EOF
chmod 644 /etc/cron.d/uat-mem-attrib
systemctl is-active crond
```

之後等下一個 **:00 / :30**：

```bash
tail -n 3 "$OUT/sums.csv"
tail -n 5 "$OUT/run.log"
```

應該會多咗一行新時間。**INT02 不用安裝。**

（我已經加咗 script 最後會印 `OUT=...`；如果冇重新上載都唔影響 cron 運作，下次有需要再上載新版即可。）
