Script 彈 `Exit 2`，好可能係 Windows 上載時變成 **CRLF（`\r\n`）** 行尾。你見到 `/tmp/uat-mem-attrib.sh` 係 3898 bytes；原本檔案係 3802 bytes，多咗約 96 個 `\r`，bash 遇到 CRLF 就會 syntax error。

先將行尾轉返 LF：

```bash
sed -i 's/\r$//' /tmp/uat-mem-attrib.sh
bash -n /tmp/uat-mem-attrib.sh && echo SYNTAX_OK
```

如果見到 `SYNTAX_OK`，再開 sampler：

```bash
chmod +x /tmp/uat-mem-attrib.sh
nohup bash /tmp/uat-mem-attrib.sh 1800 48 >/var/tmp/uat-mem-attrib.nohup 2>&1 &
```

等 15 秒後確認：

```bash
cat /var/tmp/uat-mem-attrib.nohup
ls -l /var/tmp/uat-mem-attrib.latest
OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 5 "$OUT/run.log"
tail -n 3 "$OUT/sums.csv"
ps -ef | grep '[u]at-mem-attrib.sh'
```

如果 `bash -n` 仍然報 syntax error，或者 `uat-mem-attrib.nohup` 有 error，就影返幅圖／copy 出嚟俾我。
