ps -ef | grep -i 'gnmis_ins01' | grep -v grep          # 找 java pid
ls /opt/bes/jdk/bin/jstack 2>/dev/null || find /opt/bes -name jstack 2>/dev/null | head

ls -la /tmp/uploadattc/ | head -20          # 呢個目錄本身在唔在、有無其他號
sed -n '13440,13520p' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log   # 13:37:52 之後發生咩事

SHOW FULL PROCESSLIST;   -- 睇有無長時間 running / Locked 的 SELECT
SELECT AttachID, FileName1, LENGTH(AttachData1) AS DataLen1
FROM Attachment WHERE AttachID = 2832016;

grep -n '13:20' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log | head -30

grep -n 'OutOfMemory\|Connection is not available\|Lock wait\|deadlock' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log | tail -20
