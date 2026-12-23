**Rotation + gzip are configured — but no rotated/zipped file exists yet, and the running Logstash doesn't seem to be writing to that directory.**

## What your screenshots show

`ls -lah /opt/cloud/logstash/logs`:

| File | Size | mtime |
|---|---|---|
| `logstash-plain.log` | 155 B | Dec 18 11:29 |
| `logstash-deprecation.log` | 0 B | Dec 18 11:22 |
| `logstash-slowlog-plain.log` | 0 B | Dec 18 11:22 |

- Total directory = **12K** (`du` says 8.0K). **No `.gz` file, no rotated files at all.**
- PID 4567 was started **Dec 21**, yet the log file was last modified **Dec 18 11:29**. A running Logstash should have written to its log since then — so it is not the process writing these files; they look like leftovers from an earlier run.

## Rotation config found in `log4j2.properties`

```
appender.rolling.type = RollingFile
filePattern = .../logstash-${sys:ls.log.format}-%d{yyyy-MM-dd}-%i.log.gz
TimeBasedTriggeringPolicy
SizeBasedTriggeringPolicy  size = 100MB
DefaultRolloverStrategy    max = 30
```

Same pattern for `json`, `slowlog`; pipeline logs are size-based only (100MB).

So it **will** rotate daily or at 100MB (whichever comes first), compress the rotated file with gzip, and keep up to 30 rollovers per day. Note `max = 30` is only the rollover index cap — unless there is a `Delete`/`IfLastModified` action or a cron cleanup, old daily `.gz` files are not automatically removed. Check with:

```bash
grep -nE 'Delete|IfLastModified|IfAccumulatedFile|Age' /opt/cloud/logstash/config/log4j2.properties
```

## Find where the running process actually logs

```bash
# files the running Logstash has open
ls -l /proc/4567/fd | grep -iE 'log|gz'

# where stdout / stderr go
ls -l /proc/4567/fd/1 /proc/4567/fd/2

# does it see the same filesystem (container/namespace check)?
ls -l /proc/4567/root/opt/cloud/logstash/logs

# what the stale 155-byte file contains
cat /opt/cloud/logstash/logs/logstash-plain.log

# is the RollingFile appender actually attached to the root logger?
grep -nE 'rootLogger|appenderRef' /opt/cloud/logstash/config/log4j2.properties
```

Interpretation:

- If `/proc/4567/fd/1` or `/proc/4567/fd/2` points to a **file** (e.g. `nohup.out` or another path) → that's where the current logs are; rotation/gzip isn't applied to that file.
- If it points to `/dev/null` → current logs are discarded.
- If `/proc/4567/root/...` shows a different/empty listing → process runs in a container or chroot and logs go inside it.
- If `rootLogger` doesn't reference the rolling appender → file logging is effectively off, and that explains the Dec 18 stale file.

So right now: **rotation is enabled in config, compression is planned (`.gz`), but zero files have rotated — and the 155-byte `logstash-plain.log` was not updated by the currently running PID.** The real log stream is elsewhere (stdout redirection or another directory); the commands above locate it.
