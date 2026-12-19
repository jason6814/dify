JCMD=/usr/local/bisheng-jdk-21.0.12/bin/jcmd

$JCMD -l | grep -E 'FaxImportClient|WeatherReportImportJob'

for p in $(pgrep -f 'FaxImportClient|WeatherReportImportJob'); do
  echo "===== PID $p ====="
  $JCMD "$p" GC.class_histogram | grep -Ei 'com\.mysql\.cj\.jdbc\.Driver|DriverInfo' | head -n 5
done
