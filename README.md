SHOW VARIABLES LIKE 'innodb_buffer_pool_size';   -- 先記原本值
SET GLOBAL innodb_buffer_pool_size = 134217728;  -- 調細到 128MB，會逐出頁
-- 等 resize 完成：
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_resize_status';
SET GLOBAL innodb_buffer_pool_size = <原本值>;
