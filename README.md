SHOW INDEX FROM attachment;
-- 或更清楚：
SELECT INDEX_NAME, COLUMN_NAME, SEQ_IN_INDEX, NON_UNIQUE
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name = 'attachment'
ORDER BY INDEX_NAME, SEQ_IN_INDEX;


SET SESSION lock_wait_timeout = 10;

ALTER TABLE attachment
  DROP INDEX IX_Attachment_AttachID,
  ALGORITHM = INPLACE, LOCK = NONE;
