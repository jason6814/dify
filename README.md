free -m

ps -o pid,user,rss,%mem,etimes,comm -p 1240819,3629,1544,4273,3319,1242747,2729,2762,2732 --sort=-rss
