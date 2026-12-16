SELECT start_time, query_time, lock_time, sql_text
FROM mysql.slow_log
WHERE sql_text LIKE '%IX_Attachment_AttachID%'
ORDER BY start_time DESC
LIMIT 10\G
