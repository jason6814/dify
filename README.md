JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat
JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd

$JSTAT -gcutil 1240819 1000 5
$JCMD 1240819 GC.heap_info | head -n 10
ps -o pid,rss,%mem,etimes -p 1240819
