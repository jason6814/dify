## 本轮结果：又排除了几项

| 检查 | 结果 | 结论 |
|---|---|---|
| `df -h` | `/dev/vdb1` 492G，已用 69G（15%），可用 401G | **磁盘没满** |
| `df -i` | inode 使用 1% | **inode 没满** |
| `du -xh --max-depth=2` | Logstash 总计 873M（jdk 308M、vendor 278M、plugins 233M…），logs 小到没进前 20 | 没有隐藏的大日志目录 |
| appender name | `plain_rolling`、`plain_console`、`json_rolling`、`json_console` | **与 rootLogger 引用一致（默认 plain 时）** |
| `lsattr` | 只有 `e`（extent） | 文件可写，无 immutable |
| `getenforce` | Disabled | 不是 SELinux |
| `find ... -newermt '2026-12-21 09:20:00'` | 无输出 | 确认 12-21 09:20 起没有任何新日志文件 |

所以：磁盘、inode、SELinux、文件属性、appender 命名都没问题。**剩下最关键的怀疑：运行中的 JVM 是否真的打开了日志文件句柄 —— 尤其是文件是否被删除/轮转过，而进程还在往 `deleted inode` 里写。**

## 请马上跑这 3 组命令

**1）查日志文件句柄（含 deleted）—— 最重要**

```bash
ls -l /proc/4567/fd | grep -E '/opt/cloud/logstash/logs/|\(deleted\)'
lsof -p 4567 2>/dev/null | grep -Ei '\.log|logs/'
lsof +L1 2>/dev/null | grep -i logstash
```

- 出现 `... (deleted)` → 有人 `rm` 或轮转掉了文件，但进程仍持有旧 inode 在写：磁盘空间被 delete-but-open 占着、目录里却看不到增长。`lsof +L1` 会显示它的大小。这种要重启 Logstash 才恢复新文件。
- 有指向 `/opt/cloud/logstash/logs/logstash-plain.log` 的句柄 → appender 是活的，继续查第 2 步。
- **完全没有句柄 → RollingFile appender 在运行中的 JVM 里没生效**。

**2）看运行 JVM 实际拿到的 `ls.log.*` 属性**

```bash
/opt/cloud/logstash/jdk/bin/jcmd 4567 VM.system_properties | grep -Ei '^ls\.|log4j|logging|log\.(level|format)'
/opt/cloud/logstash/jdk/bin/jcmd 4567 VM.flags | tr ' ' '\n' | grep -Ei 'log4j|logging|log\.'
```

期望看到 `ls.logs=/opt/cloud/logstash/logs`、`ls.log.format=plain`、`ls.log.level=info`。若缺失/写成了别的路径，或有 `-Dlog4j.configurationFile=...` 指向别的文件 → 就是根因。

**3）查是否有隐藏的 JVM/环境覆盖**

```bash
tr '\0' '\n' < /proc/4567/environ | grep -Ei 'JAVA_TOOL_OPTIONS|JDK_JAVA_OPTIONS|_JAVA_OPTIONS|LOG4J|LS_|LOGSTASH'
grep -nE 'log4j|logging|log\.' /opt/cloud/logstash/config/jvm.options
```

`JAVA_TOOL_OPTIONS` 这类变量会往 JVM 注入参数但不出现在 `ps` 命令行里；`jvm.options` 里也可能有 `-Dlog4j.configurationFile` 把日志配置指到别处。

## 顺带回答磁盘占用

整个 `/opt/cloud/logstash` 只有 **873M**，logs 目录 **~8K**，没有任何轮转/`.gz` 文件。现在不是"日志占满盘"，而是日志根本没写进去。如果第 1 步发现 `(deleted)` 的日志句柄，那才是真正在占磁盘的"看不见的日志"，用 `lsof +L1` 就能看到大小。

以上已记入 [F1-环境与服务器.md](C:\Projects\ISD\Doc\_agent\kb\FACTS\F1-环境与服务器.md) §10.47。
