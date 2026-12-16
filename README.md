POST /gnmis/prfunc/save 返回 500，是应用抛出了异常；具体原因要看 server.log 里的那段堆栈。请在 app 节点上执行：

bash


grep -n 'SEVERE\|Exception\|ERROR' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log | tail -20
找到最后一条错误所在的行号，然后用下面命令查看它附近的内容：

bash


sed -n '<行号-5>,<行号+40>p' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log
