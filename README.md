你呢個畫面係 **`/var/tmp`**，唔係 **`/tmp`**：  
你打咗 `cd /var` → `cd tmp`，所以見到 `uat-mem-attrib.nohup` 嗰啲舊檔；`uat-mem-attrib.sh` 本身係放喺 **`/tmp`**。所以 `cat /var/tmp/uat-mem-attrib.latest` 話冇檔係正常 —— sampler 仲未開始。

請跟住做：

```bash
ls -l /tmp/uat-mem-attrib.sh
```

有嘅話：

```bash
chmod +x /tmp/uat-mem-attrib.sh
nohup bash /tmp/uat-mem-attrib.sh 1800 48 >/var/tmp/uat-mem-attrib.nohup 2>&1 &
```

等 15–20 秒，再確認：

```bash
ls -l /var/tmp/uat-mem-attrib.latest
cat /var/tmp/uat-mem-attrib.latest
OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 5 "$OUT/run.log"
tail -n 3 "$OUT/sums.csv"
ps -ef | grep '[u]at-mem-attrib.sh'
```

如果 `/tmp/uat-mem-attrib.sh` 真係唔見（可能 reboot 清空咗 `/tmp`），就由你電腦再 upload 一次去 `/tmp`，然後重做上面 `chmod` + `nohup` 兩句。
