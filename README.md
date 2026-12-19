cat /proc/pressure/memory
vmstat 1 10
ps -eo pid,rss,%mem,args --sort=-rss | head -n 15 | cut -c1-220
dmesg -T | grep -iE 'out of memory|oom-kill|killed process' | tail -n 20
pcs status --full
