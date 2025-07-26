# Gunicorn配置文件 - 用于生产环境部署
# 文件: gunicorn.conf.py

import multiprocessing
import os

# 服务器套接字
bind = "0.0.0.0:8080"
backlog = 2048

# Worker进程
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 720  # 增加到12分钟（720秒），适应AI工作流的长时间处理
keepalive = 2

# 重启
max_requests = 1000
max_requests_jitter = 50
preload_app = True

# 日志
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# 进程命名
proc_name = 'refbook_backend'

# 临时目录
tmp_upload_dir = None

# SSL (如果需要HTTPS)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# 环境变量
raw_env = [
    'DJANGO_SETTINGS_MODULE=server.settings',
]

# 性能优化
preload_app = True
sendfile = True
reuse_port = True
