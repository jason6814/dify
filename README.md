JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat
$JSTAT -gcutil 4795 1000 5
$JCMD 4795 GC.heap_info | head -n 10
top -b -n1 -p 4795
