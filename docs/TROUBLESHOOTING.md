# OrionX 故障排除指南

> 🔧 **OrionX 反洗钱合规管理系统故障排除完整指南**  
> 🚨 **快速诊断和解决常见问题**

---

## 📋 目录

- [快速诊断](#快速诊断)
- [常见问题](#常见问题)
- [系统故障](#系统故障)
- [数据库问题](#数据库问题)
- [网络问题](#网络问题)
- [性能问题](#性能问题)
- [日志分析](#日志分析)
- [监控告警](#监控告警)
- [紧急恢复](#紧急恢复)

---

## 🚨 快速诊断

### 系统健康检查
```bash
#!/bin/bash
# health_check.sh - 快速健康检查脚本

echo "🔍 OrionX 系统健康检查"
echo "================================"

# 1. 检查服务状态
echo "📊 检查服务状态..."
systemctl is-active --quiet orionx && echo "✅ OrionX服务运行中" || echo "❌ OrionX服务未运行"
systemctl is-active --quiet postgresql && echo "✅ PostgreSQL运行中" || echo "❌ PostgreSQL未运行"
systemctl is-active --quiet redis && echo "✅ Redis运行中" || echo "❌ Redis未运行"

# 2. 检查端口
echo "🌐 检查端口..."
netstat -tlnp | grep :8000 && echo "✅ 后端端口8000正常" || echo "❌ 后端端口8000异常"
netstat -tlnp | grep :8501 && echo "✅ 前端端口8501正常" || echo "❌ 前端端口8501异常"
netstat -tlnp | grep :5432 && echo "✅ 数据库端口5432正常" || echo "❌ 数据库端口5432异常"
netstat -tlnp | grep :6379 && echo "✅ Redis端口6379正常" || echo "❌ Redis端口6379异常"

# 3. 检查API响应
echo "🔗 检查API响应..."
curl -s -f http://localhost:8000/api/v1/health > /dev/null && echo "✅ 后端API正常" || echo "❌ 后端API异常"
curl -s -f http://localhost:8501 > /dev/null && echo "✅ 前端界面正常" || echo "❌ 前端界面异常"

# 4. 检查数据库连接
echo "🗄️ 检查数据库连接..."
python3 -c "
from backend.database.connection import db_manager
try:
    with db_manager.get_cursor() as cur:
        cur.execute('SELECT 1')
    print('✅ 数据库连接正常')
except Exception as e:
    print(f'❌ 数据库连接异常: {e}')
"

# 5. 检查Redis连接
echo "💾 检查Redis连接..."
redis-cli ping > /dev/null && echo "✅ Redis连接正常" || echo "❌ Redis连接异常"

# 6. 检查磁盘空间
echo "💽 检查磁盘空间..."
df -h | grep -E "(/$|/var|/home)" | awk '{if($5+0 > 90) print "❌ 磁盘空间不足: " $0; else print "✅ 磁盘空间正常: " $0}'

# 7. 检查内存使用
echo "🧠 检查内存使用..."
free -h | awk 'NR==2{if($3/$2*100 > 90) print "❌ 内存使用率过高: " $3 "/" $2; else print "✅ 内存使用正常: " $3 "/" $2}'

echo "================================"
echo "🏁 健康检查完成"
```

### 一键修复脚本
```bash
#!/bin/bash
# auto_fix.sh - 自动修复常见问题

echo "🔧 开始自动修复..."

# 1. 重启服务
echo "🔄 重启服务..."
sudo systemctl restart orionx
sudo systemctl restart postgresql
sudo systemctl restart redis

# 2. 清理临时文件
echo "🧹 清理临时文件..."
rm -rf /tmp/orionx_*
rm -rf logs/*.log.old

# 3. 优化数据库
echo "🗄️ 优化数据库..."
sudo -u postgres psql -d orionx -c "VACUUM ANALYZE;"

# 4. 清理Redis缓存
echo "💾 清理Redis缓存..."
redis-cli FLUSHDB

# 5. 检查配置文件
echo "⚙️ 检查配置文件..."
if [ ! -f .env ]; then
    echo "创建环境配置文件..."
    cp env.example .env
fi

echo "✅ 自动修复完成"
```

---

## ❓ 常见问题

### 1. 服务启动失败

#### 问题：OrionX服务无法启动
```bash
# 症状
sudo systemctl status orionx
# 显示：Failed to start orionx.service
```

#### 解决方案：
```bash
# 1. 检查日志
sudo journalctl -u orionx -f

# 2. 检查配置文件
cat /etc/systemd/system/orionx.service

# 3. 检查Python环境
which python3
python3 --version

# 4. 检查依赖
pip list | grep -E "(fastapi|streamlit|psycopg2)"

# 5. 手动启动测试
cd /path/to/orionx
source venv/bin/activate
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

#### 修复步骤：
```bash
# 1. 重新安装依赖
pip install -r requirements.txt

# 2. 检查端口占用
sudo netstat -tlnp | grep :8000
sudo kill -9 <PID>

# 3. 重新加载systemd
sudo systemctl daemon-reload
sudo systemctl enable orionx
sudo systemctl start orionx
```

### 2. 数据库连接失败

#### 问题：无法连接到PostgreSQL
```bash
# 症状
psql: error: connection to server at "localhost" (127.0.0.1), port 5432 failed: FATAL: password authentication failed for user "orionx_user"
```

#### 解决方案：
```bash
# 1. 检查PostgreSQL服务
sudo systemctl status postgresql

# 2. 检查用户权限
sudo -u postgres psql
\du orionx_user

# 3. 重置密码
sudo -u postgres psql
ALTER USER orionx_user PASSWORD 'new_password';

# 4. 检查配置文件
sudo nano /etc/postgresql/*/main/pg_hba.conf
# 确保有：local all orionx_user md5

# 5. 重启PostgreSQL
sudo systemctl restart postgresql
```

### 3. Redis连接失败

#### 问题：无法连接到Redis
```bash
# 症状
redis.exceptions.ConnectionError: Error 111 connecting to localhost:6379. Connection refused.
```

#### 解决方案：
```bash
# 1. 检查Redis服务
sudo systemctl status redis

# 2. 启动Redis
sudo systemctl start redis
sudo systemctl enable redis

# 3. 检查配置
redis-cli config get bind
redis-cli config get port

# 4. 测试连接
redis-cli ping

# 5. 检查防火墙
sudo ufw status
sudo ufw allow 6379
```

### 4. 前端无法访问

#### 问题：Streamlit前端无法加载
```bash
# 症状
curl: (7) Failed to connect to localhost port 8501: Connection refused
```

#### 解决方案：
```bash
# 1. 检查Streamlit进程
ps aux | grep streamlit

# 2. 手动启动前端
cd /path/to/orionx
streamlit run streamlit_app/app.py --server.port 8501

# 3. 检查端口占用
sudo netstat -tlnp | grep :8501

# 4. 检查防火墙
sudo ufw allow 8501

# 5. 检查配置文件
cat streamlit_app/app.py
```

### 5. API响应慢

#### 问题：API请求响应时间过长
```bash
# 症状
curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:8000/api/v1/health"
# 响应时间 > 5秒
```

#### 解决方案：
```bash
# 1. 检查系统资源
top -o %CPU
free -h
df -h

# 2. 检查数据库性能
sudo -u postgres psql -d orionx -c "SELECT * FROM pg_stat_activity;"

# 3. 检查Redis性能
redis-cli info stats

# 4. 优化配置
# 增加工作进程数
export MAX_WORKERS=8

# 优化数据库连接池
export DB_POOL_SIZE=30
export DB_MAX_OVERFLOW=50

# 5. 重启服务
sudo systemctl restart orionx
```

---

## 🏥 系统故障

### 1. 内存不足

#### 症状：
- 系统响应缓慢
- 进程被杀死（OOM Killer）
- 内存使用率 > 90%

#### 诊断：
```bash
# 检查内存使用
free -h
cat /proc/meminfo

# 检查进程内存使用
ps aux --sort=-%mem | head -10

# 检查OOM日志
dmesg | grep -i "killed process"
journalctl | grep -i "out of memory"
```

#### 解决方案：
```bash
# 1. 释放缓存
sudo sync
echo 3 | sudo tee /proc/sys/vm/drop_caches

# 2. 重启服务
sudo systemctl restart orionx

# 3. 调整内存限制
# 在systemd服务文件中添加：
# MemoryLimit=2G
# MemoryAccounting=true

# 4. 优化应用配置
export PYTHONHASHSEED=0
export MALLOC_TRIM_THRESHOLD_=131072
```

### 2. 磁盘空间不足

#### 症状：
- 无法写入文件
- 日志文件过大
- 数据库操作失败

#### 诊断：
```bash
# 检查磁盘使用
df -h
du -sh /path/to/orionx/logs/*
du -sh /path/to/orionx/data/*

# 查找大文件
find /path/to/orionx -type f -size +100M -exec ls -lh {} \;
```

#### 解决方案：
```bash
# 1. 清理日志文件
find /path/to/orionx/logs -name "*.log" -mtime +7 -delete

# 2. 清理临时文件
rm -rf /tmp/orionx_*

# 3. 清理数据库备份
find /path/to/backups -name "*.sql.gz" -mtime +30 -delete

# 4. 压缩大文件
gzip /path/to/orionx/logs/large.log

# 5. 配置日志轮转
# 在loguru配置中添加：
# rotation="1 day"
# retention="7 days"
```

### 3. CPU使用率过高

#### 症状：
- 系统响应缓慢
- CPU使用率 > 80%
- 进程占用大量CPU

#### 诊断：
```bash
# 检查CPU使用
top -o %CPU
htop

# 检查进程CPU使用
ps aux --sort=-%cpu | head -10

# 检查系统负载
uptime
cat /proc/loadavg
```

#### 解决方案：
```bash
# 1. 优化数据库查询
# 添加索引
sudo -u postgres psql -d orionx -c "CREATE INDEX IF NOT EXISTS idx_name ON ofac_sdn_entries(name);"

# 2. 调整工作进程数
export MAX_WORKERS=2  # 减少工作进程

# 3. 优化缓存配置
# 增加Redis缓存
export REDIS_MAX_CONNECTIONS=50

# 4. 监控慢查询
sudo -u postgres psql -d orionx -c "SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"
```

---

## 🗄️ 数据库问题

### 1. 数据库连接超时

#### 症状：
```
psycopg2.OperationalError: connection to server at "localhost" (127.0.0.1), port 5432 failed: timeout expired
```

#### 解决方案：
```bash
# 1. 检查PostgreSQL配置
sudo nano /etc/postgresql/*/main/postgresql.conf
# 调整以下参数：
# shared_buffers = 256MB
# max_connections = 100
# tcp_keepalives_idle = 600
# tcp_keepalives_interval = 30
# tcp_keepalives_count = 3

# 2. 重启PostgreSQL
sudo systemctl restart postgresql

# 3. 检查连接池配置
# 在应用配置中调整：
# DB_POOL_SIZE=20
# DB_MAX_OVERFLOW=30
```

### 2. 数据库锁等待

#### 症状：
```
psycopg2.extensions.TransactionRollbackError: deadlock detected
```

#### 解决方案：
```bash
# 1. 检查锁等待
sudo -u postgres psql -d orionx -c "SELECT * FROM pg_locks WHERE NOT granted;"

# 2. 检查长时间运行的查询
sudo -u postgres psql -d orionx -c "SELECT pid, now() - pg_stat_activity.query_start AS duration, query FROM pg_stat_activity WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';"

# 3. 终止阻塞查询
sudo -u postgres psql -d orionx -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE pid = <blocking_pid>;"

# 4. 优化事务处理
# 减少事务大小
# 使用批量操作
# 避免长时间持有锁
```

### 3. 数据库性能问题

#### 症状：
- 查询响应时间 > 5秒
- 数据库CPU使用率高
- 慢查询日志频繁

#### 解决方案：
```bash
# 1. 分析慢查询
sudo -u postgres psql -d orionx -c "SELECT query, mean_time, calls FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# 2. 添加索引
sudo -u postgres psql -d orionx -c "
CREATE INDEX IF NOT EXISTS idx_sdn_name ON ofac_sdn_entries(name);
CREATE INDEX IF NOT EXISTS idx_sdn_uid ON ofac_sdn_entries(uid);
CREATE INDEX IF NOT EXISTS idx_screening_name ON screening_results(customer_name);
"

# 3. 更新统计信息
sudo -u postgres psql -d orionx -c "ANALYZE;"

# 4. 优化查询
# 使用EXPLAIN ANALYZE分析查询计划
sudo -u postgres psql -d orionx -c "EXPLAIN ANALYZE SELECT * FROM ofac_sdn_entries WHERE name ILIKE '%JOHN%';"
```

---

## 🌐 网络问题

### 1. 端口冲突

#### 症状：
```
OSError: [Errno 98] Address already in use
```

#### 解决方案：
```bash
# 1. 查找占用端口的进程
sudo netstat -tlnp | grep :8000
sudo netstat -tlnp | grep :8501

# 2. 终止占用进程
sudo kill -9 <PID>

# 3. 使用不同端口
python -m uvicorn backend.main:app --port 8001
streamlit run streamlit_app/app.py --server.port 8502

# 4. 配置防火墙
sudo ufw allow 8000
sudo ufw allow 8501
```

### 2. 网络连接超时

#### 症状：
```
httpx.ConnectTimeout: Connect timeout
```

#### 解决方案：
```bash
# 1. 检查网络连接
ping google.com
curl -I http://localhost:8000

# 2. 检查DNS解析
nslookup localhost
cat /etc/hosts

# 3. 调整超时设置
# 在应用配置中：
# HTTP_TIMEOUT=30
# DB_CONNECT_TIMEOUT=10

# 4. 检查代理设置
echo $HTTP_PROXY
echo $HTTPS_PROXY
```

---

## 📊 性能问题

### 1. 响应时间慢

#### 诊断：
```bash
# 1. 检查API响应时间
curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:8000/api/v1/health"

# 2. 检查数据库查询时间
sudo -u postgres psql -d orionx -c "SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 5;"

# 3. 检查Redis性能
redis-cli info stats | grep -E "(keyspace_hits|keyspace_misses)"
```

#### 解决方案：
```bash
# 1. 优化数据库查询
# 添加索引
# 优化SQL语句
# 使用连接池

# 2. 启用缓存
# 配置Redis缓存
# 使用应用级缓存

# 3. 调整工作进程
export MAX_WORKERS=4
export WORKER_TIMEOUT=30

# 4. 监控性能
# 使用APM工具
# 设置性能告警
```

### 2. 内存泄漏

#### 诊断：
```bash
# 1. 检查内存使用趋势
watch -n 1 'free -h'

# 2. 检查进程内存
ps aux --sort=-%mem | head -10

# 3. 检查Python内存
python -c "
import psutil
import os
process = psutil.Process(os.getpid())
print(f'内存使用: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"
```

#### 解决方案：
```bash
# 1. 重启服务
sudo systemctl restart orionx

# 2. 优化代码
# 及时释放资源
# 使用生成器
# 避免循环引用

# 3. 调整垃圾回收
export PYTHONHASHSEED=0
export MALLOC_TRIM_THRESHOLD_=131072

# 4. 监控内存使用
# 设置内存告警
# 定期重启服务
```

---

## 📝 日志分析

### 1. 应用日志分析

#### 查看日志：
```bash
# 1. 实时查看日志
tail -f logs/orionx.log

# 2. 查看错误日志
grep ERROR logs/orionx.log

# 3. 查看警告日志
grep WARNING logs/orionx.log

# 4. 按时间过滤日志
grep "2025-10-16" logs/orionx.log
```

#### 日志分析：
```bash
# 1. 统计错误类型
grep ERROR logs/orionx.log | awk '{print $4}' | sort | uniq -c

# 2. 统计API调用
grep "API调用" logs/orionx.log | wc -l

# 3. 分析性能日志
grep "处理时间" logs/orionx.log | awk '{print $NF}' | sort -n
```

### 2. 系统日志分析

#### 查看系统日志：
```bash
# 1. 查看systemd日志
sudo journalctl -u orionx -f

# 2. 查看PostgreSQL日志
sudo tail -f /var/log/postgresql/postgresql-*.log

# 3. 查看Redis日志
sudo tail -f /var/log/redis/redis-server.log
```

---

## 🚨 监控告警

### 1. 设置监控

#### 系统监控：
```bash
# 1. 安装监控工具
pip install psutil prometheus-client

# 2. 配置监控脚本
cat > monitor.py << 'EOF'
import psutil
import time
import requests

def check_system():
    cpu_percent = psutil.cpu_percent()
    memory_percent = psutil.virtual_memory().percent
    disk_percent = psutil.disk_usage('/').percent
    
    if cpu_percent > 80:
        print(f"⚠️ CPU使用率过高: {cpu_percent}%")
    
    if memory_percent > 85:
        print(f"⚠️ 内存使用率过高: {memory_percent}%")
    
    if disk_percent > 90:
        print(f"⚠️ 磁盘使用率过高: {disk_percent}%")

if __name__ == "__main__":
    check_system()
EOF

# 3. 设置定时监控
echo "*/5 * * * * /path/to/monitor.py" | crontab -
```

### 2. 告警配置

#### 邮件告警：
```bash
# 1. 安装邮件工具
sudo apt install mailutils

# 2. 配置告警脚本
cat > alert.sh << 'EOF'
#!/bin/bash
# 检查系统状态
if ! curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "OrionX服务异常" | mail -s "OrionX告警" admin@example.com
fi
EOF

# 3. 设置定时检查
echo "*/1 * * * * /path/to/alert.sh" | crontab -
```

---

## 🆘 紧急恢复

### 1. 服务完全不可用

#### 紧急恢复步骤：
```bash
# 1. 停止所有服务
sudo systemctl stop orionx
sudo systemctl stop postgresql
sudo systemctl stop redis

# 2. 清理资源
sudo pkill -f orionx
sudo pkill -f streamlit

# 3. 检查系统资源
free -h
df -h
top

# 4. 重启服务
sudo systemctl start postgresql
sudo systemctl start redis
sudo systemctl start orionx

# 5. 验证服务
curl http://localhost:8000/api/v1/health
curl http://localhost:8501
```

### 2. 数据恢复

#### 数据库恢复：
```bash
# 1. 停止服务
sudo systemctl stop orionx

# 2. 备份当前数据库
pg_dump -h localhost -U orionx_user -d orionx > backup_$(date +%Y%m%d_%H%M%S).sql

# 3. 恢复数据库
psql -h localhost -U orionx_user -d orionx < backup_file.sql

# 4. 重启服务
sudo systemctl start orionx
```

### 3. 配置恢复

#### 恢复配置文件：
```bash
# 1. 备份当前配置
cp .env .env.backup
cp config/config.yaml config/config.yaml.backup

# 2. 恢复默认配置
cp env.example .env
cp config/config.example.yaml config/config.yaml

# 3. 重新配置
nano .env
nano config/config.yaml

# 4. 重启服务
sudo systemctl restart orionx
```

---

## 📞 技术支持

### 联系方式
- **GitHub Issues**: https://github.com/your-org/orionx/issues
- **技术文档**: https://github.com/your-org/orionx/docs
- **社区论坛**: https://github.com/your-org/orionx/discussions

### 报告问题
在报告问题时，请提供以下信息：
1. 系统版本和配置
2. 错误日志和截图
3. 复现步骤
4. 已尝试的解决方案

---

**故障排除指南版本**: v2.0.0  
**最后更新**: 2025-10-16  
**维护团队**: OrionX开发团队
