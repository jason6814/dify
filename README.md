JH=/usr/local/bisheng-jdk-21.0.12   # 若进程用 21.0.8，则改路径
PID=<现场PID>
$JH/bin/jcmd $PID VM.flags | tr ' ' '\n' | grep -E 'MaxHeapSize|InitialHeapSize'
$JH/bin/jstat -gcutil $PID 1000 5
$JH/bin/jcmd $PID GC.heap_info
