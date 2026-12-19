OUT=$(cat /var/tmp/uat-mem-attrib.latest)
grep -E '^(time|2026-12-19 17:21:57|2026-12-19 17:52:04)' "$OUT/java.csv" | cut -d, -f2-11 | head -40


OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 6 "$OUT/sums.csv"
tail -n 15 "$OUT/run.log"
ps -ef | grep '[u]at-mem-attrib.sh'


OUT=$(cat /var/tmp/uat-mem-attrib.latest)
grep -E '^(time|2026-12-19 18:52:16|2026-12-19 19:22:21)' "$OUT/java.csv" | cut -d, -f2-11


echo '--- running logstash? ---'
ps -eo pid,user,rss,%mem,etimes,args | grep -i '[l]ogstash' || echo 'no logstash process'

echo '--- logstash JVM? ---'
jcmd -l | grep -i logstash || echo 'no logstash JVM'

echo '--- Java process count ---'
jcmd -l | grep -v 'jdk.jcmd' | wc -l

echo '--- install dir / service ---'
ls -ld /opt/cloud/logstash 2>/dev/null || echo 'no /opt/cloud/logstash'
systemctl list-units --type=service --state=running | grep -i logstash || echo 'no logstash systemd service'
