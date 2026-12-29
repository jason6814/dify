pcs node standby isddipvmpapi01
pcs node unstandby isddipvmpapi01
pcs status

pcs node standby isddipvmpapi02      # VIP 会切到 01（01 已是新代码）
pcs node unstandby isddipvmpapi02
pcs status

pcs status
ps -eo pid,lstart,cmd | grep -E 'api_app|job_app'   # 两台的进程启动时间都应是刚才
