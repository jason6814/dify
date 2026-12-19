好，Pacemaker 已經恢復：5 個 resources 都 `Started ISDGNMTZINT01`，即返 original active node。

## 而家即刻做：確認 script 仍在（reboot 可能清空 /tmp）

```bash
ls -l /tmp/uat-mem-attrib.sh
```

如果冇咗，就重新 upload `uat-mem-attrib.sh` 去 `/tmp`。

## 然後立即開始 sampler（趁剛重啟、baseline 最乾淨）

```bash
chmod +x /tmp/uat-mem-attrib.sh
nohup bash /tmp/uat-mem-attrib.sh 1800 48 >/var/tmp/uat-mem-attrib.nohup 2>&1 &
```

（每 30 分鐘一次 × 48 = 24 小時；想跑 4 日就用 `192` 代替 `48`。）

等 15–20 秒後確認：

```bash
cat /var/tmp/uat-mem-attrib.latest
OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 5 "$OUT/run.log"
tail -n 3 "$OUT/sums.csv"
ps -ef | grep '[u]at-mem-attrib.sh'
```

應該見到 `sample 1/48 done`、`sums.csv` 有第一行 baseline。

## 之後你唔使做嘢

明日或者 24 小時後，send 返：

```bash
OUT=$(cat /var/tmp/uat-mem-attrib.latest)
head -n 5 "$OUT/sums.csv"
tail -n 5 "$OUT/sums.csv"
head -n 20 "$OUT/java.csv"
tail -n 30 "$OUT/java.csv"
```

到時就可以睇到：由重啟 baseline 開始，**updateTodayPR / ftpmainV2、logstash、其他 JVM、cache** 各自升咗幾多。唔好再 restart，讓它自然跑。
