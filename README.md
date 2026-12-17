hostname
java -version 2>&1 | head -3; readlink -f $(command -v java); cat /usr/local/java_home.txt 2>/dev/null; ls -d /usr/local/bisheng-jdk-* 2>/dev/null
ps -eo args | grep '[j]ava' | grep -o '/usr/local/bisheng-jdk-[0-9.]*' | sort -u        # A7
ls -l /etc/logrotate.d/ | head; grep -H -E 'rotate|daily|weekly' /etc/logrotate.d/* 2>/dev/null | head -20   # A9
awk -F: '$3>=1000 || $3==0 {print $1}' /etc/passwd; grep -R '^User=' /etc/systemd/system/*.service | sort -u   # A5/B4
find /opt/bes -maxdepth 6 -name 'PRWebservice.properties' 2>/dev/null; ls -l /opt/bes/conf/server.config 2>&1   # B9
grep -Rn 'gnmisDS_mysql_drs' /opt/gnmis /opt/bes/conf 2>/dev/null | head
find / -name 'hibernate.cfg.xml' 2>/dev/null        # A5(b)

hostname
pcs status --full; pcs resource config                     # B2（看有没有 Website / batchjobs）
ls -la /root/cert/key 2>&1; find /root/cert -maxdepth 2 -type f | head -50   # A4
mount | grep -iE 'nfs|sfs|gluster'; df -hT | grep -iE 'nfs|fuse'             # A3


hostname
ls -l /opt/bws/conf/security/ 2>&1
grep -nE 'ssl_certificate' /opt/bws/conf/bws.conf
ls -l /etc/httpd/conf.d/cert 2>&1          # 旧 Apache 路径还在不在
ls /root/cert/key/*.csr 2>/dev/null | wc -l   # CSR 是 3 个还是 4 个
