hostname
ip -br a | head
pcs status --full | grep -E 'broadcast|ftpmain'


JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

$JCMD -l | grep -E 'updateTodayPR|ftpmainV2'
