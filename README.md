cat /var/tmp/uat-mem-attrib.latest
OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 5 "$OUT/run.log"
tail -n 3 "$OUT/sums.csv"
ps -ef | grep '[u]at-mem-attrib.sh'
