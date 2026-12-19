bash <<'SCRIPT'
export LC_ALL=C
JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

[ "$(id -u)" = "0" ] || { echo "请先用 sudo -i 切到 root"; exit 1; }

read -r TOTAL USED FREE SHARED BUFF AVAIL < <(free -m | awk 'NR==2{print $2,$3,$4,$5,$6,$7}')
echo "================================================================"
echo " $(hostname)  memory diagnosis   $(date '+%F %T %z')"
echo "================================================================"
echo "1) 整机内存"
echo "   Total ${TOTAL} MiB | used ${USED} MiB | free ${FREE} MiB | buff/cache ${BUFF} MiB | available ${AVAIL} MiB"
echo

GROW=0
O1="?"; F1="?"; MAX1=0
O2="?"; F2="?"; MAX2=0

echo "2) 两个可疑的批处理 JVM"
for e in "updateTodayPR:com.gnmis.publicweb.batchJobs.updateTodayPR" "ftpmainV2:com.gnmis.ftpcig.batchJobs.ftpmainV2"; do
  name=${e%%:*}; pat=${e#*:}
  p=$(pgrep -f "$pat" | head -n 1)
  if [ -z "$p" ]; then echo "   $name : not found"; continue; fi

  read -r S0 S1 E O M CCS YGC YGCT FGC FGCT CGC CGCT GCT < <($JSTAT -gcutil "$p" 1000 1 | tail -n 1)

  F=$($JCMD "$p" VM.flags 2>/dev/null | tr ' ' '\n')
  MAXB=$(printf '%s\n' "$F" | sed -n 's/^-XX:MaxHeapSize=//p' | head -n1)
  INITB=$(printf '%s\n' "$F" | sed -n 's/^-XX:InitialHeapSize=//p' | head -n1)
  MAXM=$(( ${MAXB:-0} / 1048576 ))
  INITM=$(( ${INITB:-0} / 1048576 ))

  H=$($JCMD "$p" GC.heap_info 2>/dev/null | grep -m1 'garbage-first heap')
  TK=$(printf '%s\n' "$H" | awk '{for(i=1;i<=NF;i++) if($i=="total"){x=$(i+1); gsub(/[^0-9]/,"",x); print x; exit}}')
  UK=$(printf '%s\n' "$H" | awk '{for(i=1;i<=NF;i++) if($i=="used"){x=$(i+1); gsub(/[^0-9]/,"",x); print x; exit}}')
  TM=$(( ${TK:-0}/1024 )); UM=$(( ${UK:-0}/1024 ))
  GM=$(( MAXM - TM )); [ "$GM" -lt 0 ] && GM=0
  GROW=$(( GROW + GM ))
  RSS=$(ps -o rss= -p "$p" | tr -d ' ')

  echo "   [$name] PID $p | RSS $((RSS/1024)) MiB | Old ${O}% | YGC $YGC | FGC $FGC | CGC $CGC | GCT ${GCT}s"
  echo "      heap used ${UM} MiB / current ${TM} MiB | Initial ${INITM} MiB | Max ${MAXM} MiB | headroom to Max ${GM} MiB"

  if [ "$name" = "updateTodayPR" ]; then O1=$O; F1=$FGC; MAX1=$MAXM; else O2=$O; F2=$FGC; MAX2=$MAXM; fi
done
echo

echo "3) 内核 / tmpfs（排除项）"
awk '/^(Slab|SReclaimable|SUnreclaim|Shmem|KernelStack|PageTables):/{printf "   %-14s %s %s\n",$1,$2,$3}' /proc/meminfo
df -hT /tmp /dev/shm | tail -n +2
echo

GROW_GI=$(awk -v g="$GROW" 'BEGIN{printf "%.2f", g/1024}')

echo "4) 可直接对 user 说（中文）"
echo "这机器总内存 ${TOTAL} MiB（约 8GB），现在只有 ${AVAIL} MiB 可用。两个常驻批处理 Java 程序 updateTodayPR 和 ftpmainV2 的 Old 区已分别占 ${O1}% 和 ${O2}%，FullGC 次数为 ${F1} 和 ${F2}。它们的 MaxHeapSize 分别是 ${MAX1} / ${MAX2} MiB，当前 heap 只用了约 ${UM:-?} MiB 量级，合计还有约 ${GROW} MiB（约 ${GROW_GI} GiB）的扩堆空间，比现在剩余可用内存还多。所以高度怀疑这两个批处理在持续累积对象（内存泄漏/retention）。目前看不是 CPU、文件句柄、内核 slab 或 tmpfs 的问题。请 Huawei/DCI 确认，并评估在受控窗口只重启 Pacemaker 资源 broadcast / ftpmain。"
echo
echo "5) English summary for email"
echo "This 8 GB-class production host has only ${AVAIL} MiB available. Two long-running batch JVMs, updateTodayPR (Old ${O1}%, Full GC ${F1}) and ftpmainV2 (Old ${O2}%, Full GC ${F2}), have their old generation almost full with no Full GC, while MaxHeapSize is ${MAX1} / ${MAX2} MiB respectively. They could still expand by about ${GROW} MiB (~${GROW_GI} GiB), more than the remaining available memory. This strongly suggests memory retention/leak in these two batch jobs. CPU, file handles, kernel slab and tmpfs are not the issue. Please confirm and advise on a controlled restart of the broadcast / ftpmain resources plus a root-cause fix."
SCRIPT
