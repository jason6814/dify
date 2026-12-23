grep -nE '^[[:space:]]*(log\.level|log\.format)[[:space:]]*:' /opt/cloud/logstash/config/logstash.yml
tr '\0' '\n' < /proc/4567/environ | grep -Ei 'LOG|LS_'

ls -l /proc/4567/fd | grep '/opt/cloud/logstash/logs'
ps -o pid,stat,lstart,etime,time,rss,cmd -p 4567
curl -s -m 5 http://127.0.0.1:9600/ | head -c 500; echo


stat -c '%y %n' /opt/cloud/logstash/config/log4j2.properties /opt/cloud/logstash/config/logstash.yml
date


find /opt/cloud/logstash -type f \( -name '*.log' -o -name '*.gz' \) -newermt '2026-12-21 23:00' -ls
