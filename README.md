leak:
TOTAL=$(free -m | awk 'NR==2{print $2}')
ps -eo pid,rss=,args= | grep -E '[u]pdateTodayPR|[f]tpmainV2' | \
awk -v total="$TOTAL" '{
  printf "PID %s: %.1f MiB (%.2f%% of RAM)\n", $1, $2/1024, $2/1024/total*100;
  s += $2
} END {
  printf "TOTAL: %.1f MiB = %.2f GiB (%.2f%% of %d MiB RAM)\n", s/1024, s/1048576, s/1024/total*100, total
}'


top10:
ps -eo pid,user,rss,%mem,args --sort=-rss | head -n 11 | cut -c1-200
