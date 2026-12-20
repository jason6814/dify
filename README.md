JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

$JCMD 4795 GC.class_histogram | head -n 30
$JCMD 4795 GC.class_histogram | grep -Ei 'DriverInfo|mysql\.cj\.jdbc\.Driver' | head
$JSTAT -gc 4795 1000 5
