leak:
ps -eo pid,user,rss,%mem,etimes,args | grep -E '[u]pdateTodayPR|[f]tpmainV2'
