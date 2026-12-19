bash <<'SCRIPT'
export LC_ALL=C
JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

echo "================================================================"
echo " PACEMAKER + BATCH RESOURCE MEMORY   $(date '+%F %T')   $(hostname)"
echo "================================================================"

echo
echo "1) Pacemaker 完整状态：pcs status --full"
pcs status --full

echo
echo "2) 每个 Pacemaker 资源对应的 Java 进程内存"
printf "%-10s %-22s %-8s %9s %15s %8s %5s %s\n" "RESOURCE" "PROCESS" "PID" "RSS_MiB" "HEAP_USED/TOTAL" "OLD_%" "FGC" "FLAG"
for e in "broadcast:updateTodayPR" "fax:FaxClient.properties" "td_fax:FaxTDClient.properties" "weather:WeatherReportImportJob" "ftpmain:ftpmainV2"; do
  res=${e%%:*}; pat=${e#*:}
  p=$(pgrep -f "$pat" 2>/dev/null | head -n 1)
  if [ -z "$p" ]; then
    printf "%-10s %-22s %s\n" "$res" "${pat%%.*}" "NO PROCESS FOUND"
    continue
  fi

  read -r S0 S1 E O M CCS YGC YGCT FGC FGCT CGC CGCT GCT < <($JSTAT -gcutil "$p" 1000 1 | tail -n 1)
  RSS=$(ps -o rss= -p "$p" | tr -d ' ')
  H=$($JCMD "$p" GC.heap_info 2>/dev/null | grep -m1 'garbage-first heap')
  UK=$(printf '%s\n' "$H" | awk '{for(i=1;i<=NF;i++) if($i=="used"){x=$(i+1); gsub(/[^0-9]/,"",x); print x; exit}}')
  TK=$(printf '%s\n' "$H" | awk '{for(i=1;i<=NF;i++) if($i=="total"){x=$(i+1); gsub(/[^0-9]/,"",x); print x; exit}}')
  UM=$(( ${UK:-0} / 1024 ))
  TM=$(( ${TK:-0} / 1024 ))
  RM=$(( ${RSS:-0} / 1024 ))

  CHECK=$(awk -v o="${O:-0}" -v f="${FGC:-1}" 'BEGIN{print (o>=95 && f==0)?1:0}')
  FLAG=""
  [ "$CHECK" = "1" ] && FLAG="<== CHECK: Old nearly full, FGC=0"

  printf "%-10s %-22s %-8s %9s %15s %8s %5s %s\n" "$res" "${pat%%.*}" "$p" "$RM" "${UM}/${TM}" "${O:-?}" "${FGC:-?}" "$FLAG"
done

echo
echo "3) Failed Actions / 非正常状态关键字"
pcs status --full 2>&1 | grep -iE 'FAILED|failure|unclean|blocked|offline|stopped|disabled' || echo "(none found)"

echo
echo "4) Fail counts"
pcs resource failcount show 2>&1 | head -n 30
SCRIPT
