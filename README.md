OUT=$(cat /var/tmp/uat-mem-attrib.latest)
grep -E '^(time|2026-12-19 17:21:57|2026-12-19 17:52:04)' "$OUT/java.csv" | cut -d, -f2-11 | head -40


OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 6 "$OUT/sums.csv"
tail -n 15 "$OUT/run.log"
ps -ef | grep '[u]at-mem-attrib.sh'
