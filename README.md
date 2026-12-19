for i in $(seq 1 20); do
  date '+%F %T'
  free -m | awk 'NR==2{printf "used=%s MiB  available=%s MiB\n",$3,$7}'
  sleep 3
done
