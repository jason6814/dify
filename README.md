JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd
JSTAT=/usr/local/bisheng-jdk-21.0.12/bin/jstat

for p in 2762 3319; do
  echo "===== PID $p ====="
  $JSTAT -gcutil $p 1000 5
  $JCMD $p VM.flags | tr ' ' '\n' | grep -E 'MaxHeapSize|InitialHeapSize'
done


ls -l /opt/batchjobs/log/genPR.sh.log* /opt/batchjobs/log/ftpmain*.log* 2>/dev/null
tail -n 30 /opt/batchjobs/log/genPR.sh.log 2>/dev/null
tail -n 30 /opt/batchjobs/log/ftpmain_v2_error.log 2>/dev/null
