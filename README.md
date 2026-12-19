free -m
ps -eo pid,ppid,user,rss,%mem,etimes,comm,args --sort=-rss | head -n 30 | cut -c1-240

JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
for p in $($JCMD -l | awk '$2 !~ /jdk\.jcmd/ {print $1}'); do
  echo "===== PID $p ====="
  $JCMD $p GC.heap_info 2>&1 | head -n 12
done

grep -E '^(Slab|SReclaimable|SUnreclaim|PageTables|KernelStack|Shmem):' /proc/meminfo
df -hT /tmp /dev/shm
