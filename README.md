要驗證「建索引期間會唔會鎖住整張表」，最直接的方式是用兩個連接一邊建索引、一邊做讀寫探測，並查看 metadata lock 狀態。按下面步驟重做一次：

## 準備：先刪除索引（回復到沒有這個索引的狀態）

```sql
ALTER TABLE attachment
  DROP INDEX IX_Attachment_AttachID,
  ALGORITHM = INPLACE, LOCK = NONE;

SHOW INDEX FROM attachment;   -- 確認只剩 PRIMARY + IX_Attachment1
```

## 開兩個 Navicat 連接（A = DDL，B = 探測）

### A 窗口：開始建索引

```sql
SET SESSION lock_wait_timeout = 10;
ALTER TABLE attachment
  ADD INDEX IX_Attachment_AttachID (AttachID),
  ALGORITHM = INPLACE, LOCK = NONE;
```

**在 A 窗口提交給資料庫後，不要等它返回結果**，立即切去 B 窗口反覆執行（建索引可能只有幾秒，要快）。

### B 窗口：探測有沒有被鎖住

**① 查看 metadata lock（最直接）**

```sql
SELECT THREAD_ID, OBJECT_NAME, LOCK_TYPE, LOCK_DURATION, LOCK_STATUS
FROM performance_schema.metadata_locks
WHERE OBJECT_NAME = 'attachment';
```

正常的線上 DDL 期間，你應該會看到：

- DDL 那個 session 持有一個 MDL（多數是 `SHARED_UPGRADABLE`，以實測為準）；
- 不會有其他 session 排隊等候；
- `sys.schema_table_lock_waits` 應該是空的：

```sql
SELECT * FROM sys.schema_table_lock_waits\G
```

**② 查看進程狀態**

```sql
SHOW FULL PROCESSLIST;
```

A 那行應該顯示 `Creating index`；B 的查詢應該立即返回（不應該長時間顯示 `Waiting for table metadata lock`）。

**③ 實測讀寫（證明沒有鎖住整張表）**

```sql
-- 讀
SELECT COUNT(*) FROM attachment WHERE AttachID = 2832016;

-- 寫（在 transaction 裏試，之後 rollback，不會改到資料）
START TRANSACTION;
UPDATE attachment SET Header = Header WHERE ID = (SELECT MIN(ID) FROM attachment);
SELECT TIMEDIFF(NOW(6), @t0) AS 用時;   -- 先 SET @t0=NOW(6) 再 UPDATE
ROLLBACK;
```

如果寫入能在毫秒級完成，就說明沒有被表的鎖擋住。

## 預期結果

| 觀察 | 正常（`LOCK=NONE`） |
|---|---|
| ALTER 的 State | `Creating index` |
| 讀 | 立即返回 |
| 寫 | 立即返回 |
| `schema_table_lock_waits` | 空 |
| EXCLUSIVE 鎖 | 只在**開始與結束**極短時間出現，之後會釋放 |

## 你之前可能見到「像鎖住整張表」的兩種原因

1. **ALTER 根本沒拿到鎖**：`SHOW PROCESSLIST` 顯示 `Waiting for table metadata lock`，原因是當時有其他長事務／長查詢卡住了。這段時間裏，所有之後對 `attachment` 的操作（SELECT/INSERT/UPDATE）都會排在 ALTER 後面；看起來就像整張表被鎖住，這也是最常見的陷阱。  
   驗證方法：`SELECT * FROM sys.schema_table_lock_waits\G`，會顯示 waiting 與 blocking 的實際 session 和 SQL。
2. **用了 `ALGORITHM=COPY`**（例如沒有寫 `ALGORITHM`／`LOCK` 而自行降級）：COPY 會在複製整張表的期間阻塞寫入。用 `SHOW WARNINGS` 或 `SHOW PROCESSLIST` 查看 state，可以分辨。

## 一個提醒

上面實驗完，記得立即把索引建回（如果探測期間 DDL 已經成功，就不用再做）；測試期間不要讓索引長時間空缺，否則查看 PDF 會回到全表掃描。

如果你想觀察的時間長一點，可以先建一張測試表（只含 AttachID 等必要欄，不要 blob），然後在那張表上做相同實驗；這樣不會影響真實資料，也比較容易抓到 lock 狀態。
