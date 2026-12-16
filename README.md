# 最可靠：該進程正在寫的檔案
ls -l /proc/<pid>/fd 2>/dev/null | grep -i '\.log'
# 或者
lsof -p <pid> 2>/dev/null | grep -i log
# 冇 lsof 就：
find /proc/<pid>/fd -maxdepth 1 -type l -printf '%l\n' 2>/dev/null | grep -i log
