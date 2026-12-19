free -m
ps -eo pid,user,rss,%mem,etimes,args --sort=-rss | head -n 30 | cut -c1-240
