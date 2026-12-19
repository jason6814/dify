OUT=$(cat /var/tmp/uat-mem-attrib.latest)
tail -n 3 "$OUT/sums.csv"

OUT=$(cat /var/tmp/uat-mem-attrib.latest)
head -n 5 "$OUT/sums.csv"
tail -n 5 "$OUT/sums.csv"
head -n 3 "$OUT/java.csv"
tail -n 30 "$OUT/java.csv"
