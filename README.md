From your screenshots, the Logstash process is already telling you the path (this is UAT `ISDGNMTZINT01`, PID 4567):

```
--path.settings /opt/cloud/logstash/config --path.logs /opt/cloud/logstash/logs
```

So the logs are in **`/opt/cloud/logstash/logs`**. That's why `/etc/logstash`, `/var/log/logstash` and `logstash.service` don't exist — this is a tarball install, not an RPM/DEB/service install. (I've recorded this under §10.47 in [F1-环境与服务器.md](C:\Projects\ISD\Doc\_agent\kb\FACTS\F1-环境与服务器.md).)

## Commands to check how much disk the logs use

```bash
# 1. Total size of the log directory
du -sh /opt/cloud/logstash/logs

# 2. Largest files first
du -ah /opt/cloud/logstash/logs | sort -rh | head -20

# 3. File sizes with dates (find the active log file)
ls -lh /opt/cloud/logstash/logs

# 4. Free space left on that filesystem
df -h /opt/cloud/logstash/logs
```

`du` shows the real space used by files; `ls -lh` output is the quickest way to see whether logs are rotated or whether one file has grown huge.

## Check for space held by deleted-but-open files

If `df` says the disk is almost full but `du` shows only a little, a log was deleted while Logstash still holds it open (common when `rm` is used instead of rotation):

```bash
lsof +L1 | grep -i logstash
# alternative:
ls -l /proc/4567/fd | grep -i deleted
```

Then restart Logstash (or truncate the file in place, see below) to release the space.

## If a log file is too big

1. Look at the logging config (rotation settings live here):
   ```bash
   grep -n -i -E 'logstash-.*log|Rollover|SizeBased|max=' /opt/cloud/logstash/config/log4j2.properties
   ```
   If the appender doesn't rotate by size (e.g. only `DefaultRolloverStrategy max="7"`), a busy pipeline can make `logstash-plain.log` grow without limit.

2. Safe way to reclaim space **without stopping Logstash** (loses old log content, so only after confirming with the team):
   ```bash
   truncate -s 0 /opt/cloud/logstash/logs/logstash-plain.log
   ```
   Do **not** `rm` the active log file — the space won't be freed until Logstash restarts, and you'd also break file-based log continuity.

3. For a permanent fix, either add a size-based rollover in `log4j2.properties` or configure logrotate with `copytruncate` for `/opt/cloud/logstash/logs/*.log`.

Note this is confirmed for the UAT host only; if you run the same checks on production, adjust the path if it differs.
