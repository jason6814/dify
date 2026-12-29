/usr/local/bisheng-jdk-21.0.12/bin/jcmd 1570374 GC.run

/usr/local/bisheng-jdk-21.0.12/bin/jstat -gcutil 1570374 1000 3

/usr/local/bisheng-jdk-21.0.12/bin/jcmd 1570374 GC.heap_info | head -n 10
