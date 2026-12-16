方向对了，但这张图只是 `SHOW VARIABLES` 的**原值**（`21474836480` = 20GB），下面四句还没有真正执行。另外有几个细节要注意：

## 先看看你的 chunk / instances（决定能调多小）

```sql
SHOW VARIABLES LIKE 'innodb_buffer_pool_chunk_size';
SHOW VARIABLES LIKE 'innodb_buffer_pool_instances';
```

- 大小必须是 `chunk_size × instances` 的整数倍，否则 MySQL 会自动向上调整，可能给 warning；
- 例如 chunk=128M、instances=8 → 最小单位是 1GB，你写 `134217728`（128M）会被调到 1GB（其实也可以，仍然会清走大部分页）。

## 正确的执行方式（分开跑，不要一次全选）

**① 记录基线（此时池是热的）**

```sql
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_pages_data';
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads';
```

**② 调小**

```sql
SET GLOBAL innodb_buffer_pool_size = 1073741824;   -- 1GB（若 chunk×instances 要求更大，就按它調整）
```

**③ 等它完成（要看到 `pages_data` 明显下降）**

```sql
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_resize_status';
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_pages_data';
```

- `resize_status` 空 / 显示 `Completed resizing buffer pool from ... to ...` 才继续；
- 此时 `pages_data` 应差不多等于新容量。

**④ 调回原值**

```sql
SET GLOBAL innodb_buffer_pool_size = 21474836480;
-- 再等 resize 完成
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_resize_status';
```

**⑤ 证明清空了**

```sql
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_pages_data';   -- 调回後仍然低（不會自己回溫）
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads';        -- 跑一次查詢後會跳升
```

## 兩個提醒

1. **确认你連的實例**：你之前截圖勾選的是 `ISDSUBTZDBS02-UAT`（Subscriber UAT），而 `attachment` 表在 GNMIS 主庫。改 buffer pool 要在 GNMIS 那個實例上做，否則你清的是另一個 DB 的 cache。  
2. 調小會令性能下降（熱資料要重讀），**UAT 才做，生產不要這樣搞**。  
3. `SET GLOBAL` 只改 runtime；雲 RDS 若該參數屬於「需重啟生效」的參數組，可能唔允許動態改，會報錯——報錯就代表這條路走不通，只能 Reboot。

做完之後再跑你那個 drop + add index，計時 + 看 `Innodb_buffer_pool_reads` 差額，就可以區分「第一次好耐」究竟係 cold cache 定係 metadata lock。
