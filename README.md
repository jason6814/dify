Script 其實跑成功咗（有 `sample done; java rss=...`），所以資料一定寫咗去某個目錄，只係唔係你打嘅嗰個 path。

先搵返實際目錄：

```bash
ls -ld /var/tmp/uat-mem-attrib-continuous* 2>/dev/null
find /var/tmp -maxdepth 2 -name sums.csv -mmin -15 -ls
hostname -s
env | grep '^OUT='
```

最有機會係目錄名同你假設唔同（例如 `hostname -s` 出咗 FQDN，或者之前 shell 有 exported `OUT`）。

我已經更新 script：跑完會多印一行：

```text
OUT=/var/tmp/uat-mem-attrib-continuous-...
```

所以你重新上載最新版 [uat-mem-attrib-once.sh](C:/Projects/ISD/Doc/_agent/work/2026-12-19-gnmisprdint01-memory-triage/uat-mem-attrib-once.sh) 到 `/tmp/uat-mem-attrib.sh`，做：

```bash
sed -i 's/\r$//' /tmp/uat-mem-attrib.sh
chmod 755 /tmp/uat-mem-attrib.sh
unset OUT
/tmp/uat-mem-attrib.sh
```

最後一行 `OUT=...` 就係真正目錄。之後由嗰個目錄睇：

```bash
tail -n 3 "$OUT/sums.csv"
head -n 2 "$OUT/java.csv"
```

如果 `ls -ld /var/tmp/uat-mem-attrib-continuous*` 完全冇 output，將上面 `find` 同 `hostname -s` 嘅 output 貼返俾我，我再幫你睇。
