## 目前结论

**已排除的：**

- `logstash.yml` 没有设置 `log.level` / `log.format`（默认 info / plain），环境变量也没有覆盖，**不是级别问题**。
- 进程 4567 状态 `Sl`，API `http://127.0.0.1:9600` 返回 **green**，版本 7.17.29 → 进程存活且正常。
- `log4j2.properties`（12-18 11:19）和 `logstash.yml`（2025-06-18）的修改时间都**早于**进程启动（12-21 09:20:01），不是"改完配置没重启"。
- 之前邮件说的"12-21 23:34 启动"与实机 `ps` 不符，应以 **12-21 09:20:01** 为准；你上一条 `find -newermt '2026-12-21 23:00'` 漏掉了 09:20–23:00 这段。

**仍未解释：** 进程健康，但 12-18 之后日志文件再没被写过。`stdout/stderr` 都是 `/dev/null`，所以 Log4j 的初始化报错也被吞掉了。

## 请接着跑这 4 项检查（按优先级）

**1. 磁盘/inode 是否满 —— 还没查过，这是"进程正常但不写日志"最常见的原因：**

```bash
df -h /opt/cloud/logstash/logs
df -i /opt/cloud/logstash/logs
du -xh --max-depth=2 /opt/cloud/logstash | sort -rh | head -20
```

若 `Use%` 或 inode 为 100%，RollingFile appender 写不进去，但 API 仍会显示 green。

**2. appender 名字和 rootLogger 引用是否匹配：**

```bash
grep -nE '^appender\.(rolling|json_rolling|console|json_console)\.name' \
  /opt/cloud/logstash/config/log4j2.properties
grep -nE '^rootLogger\.appenderRef' \
  /opt/cloud/logstash/config/log4j2.properties
```

引用写的是 `${sys:ls.log.format}_rolling` / `_console`，默认 plain 时必须有 `appender.rolling.name = plain_rolling`、`appender.console.name = plain_console`。名字对不上 → Log4j 报 "Could not find Appender"，但错误进了 `/dev/null`，症状正好就是你现在这样。

**3. 运行中的 JVM 有没有真正打开日志文件**（之前的 grep 匹配到了 jar，需限定 logs 目录）：

```bash
ls -l /proc/4567/fd | grep '/opt/cloud/logstash/logs/'
tr '\0' ' ' < /proc/4567/cmdline; echo
```

正常应看到指向 `/opt/cloud/logstash/logs/logstash-plain.log` 的句柄；**没有输出 = 滚动 appender 在运行进程里没生效**。第二条顺便确认没有隐藏的 `--log.level` / `--log.format` 参数。

**4. 用正确的启动时间重搜最近日志文件：**

```bash
find /opt/cloud/logstash -type f \( -name '*.log' -o -name '*.gz' \) \
  -newermt '2026-12-21 09:20:00' -ls
lsattr /opt/cloud/logstash/logs/logstash-plain.log
getenforce 2>/dev/null
```

## 关于日志占多少磁盘

- 目前 `/opt/cloud/logstash/logs` 只有约 **8K**、3 个文件，**没有任何 `.gz`/轮转文件**；不是日志占满盘，而是根本没在写。
- 轮转配置本身正确：`RollingFile` + 每天 `TimeBasedTriggeringPolicy` + `SizeBasedTriggeringPolicy 100MB` + `.gz`。
- 先按 1–3 找出"不写日志"的原因；恢复写入后再用 `du -sh /opt/cloud/logstash/logs`、`ls -lah /opt/cloud/logstash/logs` 看实际增长与轮转。

以上已记入 [F1-环境与服务器.md](C:\Projects\ISD\Doc\_agent\kb\FACTS\F1-环境与服务器.md) §10.47。
