SHOW CREATE TABLE attachment;

SELECT INDEX_NAME, COLUMN_NAME, SEQ_IN_INDEX, NON_UNIQUE
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name = 'attachment'
ORDER BY INDEX_NAME, SEQ_IN_INDEX;
