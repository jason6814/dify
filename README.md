# 1. 实际目录、文件、大小
ls -lah /opt/cloud/logs
du -sh /opt/cloud/logs
du -ah /opt/cloud/logs | sort -rh | head -20

# 2. 确认进程正在写的是这个文件
ls -l /proc/4567/fd | grep '/opt/cloud/logs/'

# 3. 确认轮转 + gzip 有没有实际发生（找 .gz、看日期）
ls -lah /opt/cloud/logs/*.gz 2>/dev/null | tail -20
find /opt/cloud/logs -maxdepth 1 -type f \( -name '*.log' -o -name '*.gz' \) \
  -printf '%TY-%Tm-%Td %TH:%TM %10s %p\n' | sort
