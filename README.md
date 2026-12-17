app01：grep -v '^#' /etc/logrotate.conf | sed '/^$/d'（看全局默认 weekly/rotate）。
app01：ls -la /opt/bes/node_prdapp01/instances/gnmis_ins01/logs/ | head（看 BES 日志有没有自己轮转）。
