curl -s http://localhost:9600/_node/settings?pretty | grep -i -B2 -A4 '"path"'
# or, with jq:
curl -s http://localhost:9600/_node/settings | jq '.settings.path.logs // .path.logs'

# RPM/DEB install
grep -n 'path.logs' /etc/logstash/logstash.yml
# Tarball install (value is relative to LS_HOME if not absolute)
grep -n 'path.logs' /usr/share/logstash/config/logstash.yml


ps -ef | grep '[l]ogstash'          # look for --path.logs and --path.settings
systemctl cat logstash              # or: cat /etc/default/logstash

ls -lt /var/log/logstash/
# typical: logstash-plain.log, logstash-json.log (+ rotated .log.YYYY-MM-DD)
tail -f /var/log/logstash/logstash-plain.log
