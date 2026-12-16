# app01
grep -n 'Request processing failed\|Servlet.service()\|Not a directory\|NullPointerException\|Lock wait timeout' \
  /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log | tail -20

# app02（路径由你 ls 确认）
ls -d /opt/bes/node_uatapp*/instances/*/logs
grep -n 'Request processing failed\|Servlet.service()\|Not a directory\|NullPointerException\|Lock wait timeout' \
  /opt/bes/node_uatapp02/instances/gnmis_ins02/logs/server.log 2>/dev/null | tail -20
找到行号后（例如 15460）：

bash


sed -n '15440,15510p' /opt/bes/node_uatapp01/instances/gnmis_ins01/logs/server.log
