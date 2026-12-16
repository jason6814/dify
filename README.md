我已經把你提供的日誌路徑寫入知識庫，之後不會再使用舊路徑。

**實際日誌位於 BES 實例日誌，即 `server.log`**；你在 `ISDGNMTZTAPP01` 上看到的就是：

```
/opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log
```

我已在以下四處更正：`_agent\kb\FACTS\F6-接口与业务规则.md`（§六）、`_agent\kb\CODE\02-GNMIS主应用.md`、`_agent\kb\CODE\08-横切索引.md` 和 `05-Ops\GNMIS 常用路径速查卡.md`。註記會寫明：原碼 `log4j2.xml` 聲明了 `/tmp/gnmis/gnmis.log`，但 UAT 未見該檔案；實際應查看實例的 `server.log`。

## 你那行日誌的關鍵內容

```
[FunctionDAO:1223] [insertAttachment] karl1:/tmp/uploadattc/2832016
```

這句話表示，保存附件時正在讀取 **`/tmp/uploadattc/2832016`**。這裡的 attachID 已去掉 GUID，只留下 `2832016`，與查看時 URL 中 `2832016-35a3…/0` 去掉 GUID 後的結果一致。因此，查看請求應該能命中該臨時目錄；若命中後仍然卡住，就不只是命中了目錄。

## 貼出 504 截圖那台機器的下一步

在 `ISDGNMTZTAPP01` 上，圍繞那行日誌所在時間查看：

```bash
sed -n '13430,13520p' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log
```

```bash
grep -n 'Exception\|ERROR\|Lock\|Timeout\|document/pdf' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log | tail -40
```

同時查看實際臨時目錄：

```bash
ls -la /tmp/uploadattc/2832016 /tmp/uploadattc/2832016/sub0 2>/dev/null
```

## 另外：確認是 BWS 還是應用卡住

**在入口機（10.164.30.93）**：

```bash
grep -n 'upstream timed out' /opt/bws/logs/error.log | tail -10
grep -n 'document/pdf' /opt/bws/logs/access.log | tail -10
```

**直接在 app 機器上繞過 BWS，查後端端口**（18080 或 18081；從日誌中的 `httpWorkerThread-18080-37` 看，該實例為 18080）：

```bash
curl -k -s -o /dev/null -w '%{http_code} %{time_total}\n' \
  'http://127.0.0.1:18080/gnmis/document/pdf/2832016-35a3b4b7-46e0-46ac-a7de-ad6d626077cd/0'
```

- 在 app 的本機 curl 很快返回 200/404，但經入口回 504，則是 **BWS 的超時或緩衝問題**，需要查看 `proxy_read_timeout`、`proxy_buffering`，或確認 PDF 很大；
- 在 app 的本機 curl 也卡住，則是 **應用問題**，多半卡在 DB（`Attachment` 表，可能被剛才的 `insertAttachment`／`updateAttachment` 鎖住），需要查看 `server.log` 的 exception 與 DB 鎖。

請把那幾行結果貼給我，我直接判斷是哪一邊。
