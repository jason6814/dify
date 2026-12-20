date; free -m
pcs status --full | grep -E '^ *\* (broadcast|ftpmain)'
jcmd -l | grep -E 'updateTodayPR|ftpmainV2'
ps -eo pid,rss,%mem,etimes,args --sort=-rss | head -n 20 | cut -c1-240
