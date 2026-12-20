jcmd -l | grep 4795
ps -o pid,rss,args -p 4795 | cut -c1-300
