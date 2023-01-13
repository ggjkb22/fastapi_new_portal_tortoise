import multiprocessing

# 是否守护进程
daemon = False

# 绑定地址
bind = '127.0.0.1:59999'

# pid文件地址
pidfile = 'gunicorn.pid'

# 项目地址
chdir = '.'

# 进程类型为uvicorn
worker_class = 'uvicorn.workers.UvicornWorker'

# 并行工作进程数
workers = multiprocessing.cpu_count()

# 每个进程的线程数(uvicorn是单进程ASGI,理论上线程数为1就可以了)
threads = 2

# 错误日志级别
loglevel = 'debug'
# 日志格式
access_log_format = '%(t)s %(p)s %(h)s "%(r)s" %(s)s %(L)s %(b)s %(f)s" "%(a)s"'

# 日志文件
accesslog = "./log/gunicorn_access.log"
errorlog = "./log/gunicorn_error.log"
