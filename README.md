# 最可靠：該進程正在寫的檔案
ls -l /proc/<pid>/fd 2>/dev/null | grep -i '\.log'
# 或者
lsof -p <pid> 2>/dev/null | grep -i log
# 冇 lsof 就：
find /proc/<pid>/fd -maxdepth 1 -type l -printf '%l\n' 2>/dev/null | grep -i log


grep -n 'upstream timed out' /opt/bws/logs/error.log | tail -20
tail -100 /opt/bws/logs/error.log
grep -n 'document/pdf' /opt/bws/logs/access.log | tail -10


grep -rn '2832016\|document/pdf' /opt/bes/node_*/instances/*/logs/server.log 2>/dev/null | tail -20
