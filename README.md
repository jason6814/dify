grep -nE ' (ERROR|FATAL) |OutOfMemoryError|Caused by:|Exception' /opt/batchjobs/log/genRSS.sh.log | head -n 50
