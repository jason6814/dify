# 1) 全盘找 monitor_*.sh（无输出 = 没有）
sudo find / -name 'monitor_*.sh' -not -path '/proc/*' -not -path '/sys/*' 2>/dev/null

# 2) 看 cron / systemd / 启动脚本有没有在调它（无输出 = 没有）
sudo grep -RIl 'monitor_bes_log\|monitor_pr_webservice\|monitor_httpd\|batchjobs/log' \
  /etc /var/spool/cron /opt /usr/local 2>/dev/null
