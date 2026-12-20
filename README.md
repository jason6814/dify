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

JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
$JCMD -l | while read -r p cls rest; do
  [ -d "/proc/$p" ] || continue
  rss=$(ps -o rss= -p "$p" | tr -d ' ')
  pm=$(ps -o %mem= -p "$p" | tr -d ' ')
  usr=$(ps -o user= -p "$p" | tr -d ' ')
  [ -n "$rss" ] && printf "%s %-10s %8.1f MiB %5s %s\n" "$p" "$usr" "$(awk -v r=$rss 'BEGIN{print r/1024}')" "$pm" "$cls"
done | sort -k3 -nr | head -n 15




OUT=$(cat /var/tmp/uat-mem-attrib.latest)
cut -d, -f2,3 "$OUT/java.csv" | sort -u
#count obj
/usr/local/bisheng-jdk-21.0.12/bin/jcmd 2977 GC.class_histogram -all=true | grep -Ei 'java\.sql\.DriverInfo|com\.mysql\.cj\.jdbc\.Driver'

#check heap
/usr/local/bisheng-jdk-21.0.12/bin/jstat -gcutil 3155 1000 5
/usr/local/bisheng-jdk-21.0.12/bin/jcmd 3155 GC.heap_info | head -n 10








