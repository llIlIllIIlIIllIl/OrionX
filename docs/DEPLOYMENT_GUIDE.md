# OrionX 部署指南

> 🚀 **OrionX 反洗钱合规管理系统生产环境部署完整指南**  
> 🏗️ **从开发环境到生产环境的完整部署流程**

---

## 📋 目录

- [部署概览](#部署概览)
- [环境要求](#环境要求)
- [快速部署](#快速部署)
- [详细部署](#详细部署)
- [Docker部署](#docker部署)
- [Kubernetes部署](#kubernetes部署)
- [配置管理](#配置管理)
- [监控告警](#监控告警)
- [备份恢复](#备份恢复)
- [故障排除](#故障排除)

---

## 🌐 部署概览

### 部署架构图
```
┌─────────────────────────────────────────────────────────┐
│                    Load Balancer                         │
│                  (Nginx/HAProxy)                         │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                Streamlit Frontend                       │
│                   (Port 8501)                           │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                 FastAPI Backend                         │
│                   (Port 8000)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │ OFAC API │  │ 筛查 API │  │ 系统 API │  │ 认证 API  ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                PostgreSQL Database                       │
│                   (Port 5432)                           │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                  Redis Cache                            │
│                   (Port 6379)                           │
└─────────────────────────────────────────────────────────┘
```

### 部署选项
- 🚀 **快速部署** - 单机部署，适合测试和小规模使用
- 🏗️ **Docker部署** - 容器化部署，适合中等规模
- ☸️ **Kubernetes部署** - 集群部署，适合大规模生产环境

---

## 💻 环境要求

### 硬件要求

#### 最小配置（测试环境）
- **CPU**: 2核心
- **内存**: 4GB RAM
- **存储**: 20GB SSD
- **网络**: 100Mbps

#### 推荐配置（生产环境）
- **CPU**: 4核心+
- **内存**: 8GB+ RAM
- **存储**: 100GB+ SSD
- **网络**: 1Gbps+

### 软件要求

#### 操作系统
- **Linux**: Ubuntu 20.04+, CentOS 8+, RHEL 8+
- **macOS**: 10.15+
- **Windows**: Windows 10+ (WSL2推荐)

#### 必需软件
- **Python**: 3.11+
- **PostgreSQL**: 13+
- **Redis**: 6.0+
- **Node.js**: 16+ (可选，用于前端构建)

---

## ⚡ 快速部署

### 一键部署脚本
```bash
#!/bin/bash
# 快速部署脚本

# 1. 克隆项目
git clone https://github.com/your-org/orionx.git
cd orionx

# 2. 运行部署脚本
chmod +x deploy.sh
./deploy.sh --env production

# 3. 访问系统
echo "系统已部署完成！"
echo "前端地址: http://localhost:8501"
echo "API文档: http://localhost:8000/docs"
```

### 部署脚本内容
```bash
#!/bin/bash
# deploy.sh - 一键部署脚本

set -e

# 配置参数
ENV=${1:-development}
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-5432}
DB_NAME=${DB_NAME:-orionx}
DB_USER=${DB_USER:-orionx_user}
DB_PASSWORD=${DB_PASSWORD:-your_password}
REDIS_URL=${REDIS_URL:-redis://localhost:6379}

echo "🚀 开始部署 OrionX 系统..."
echo "环境: $ENV"

# 1. 安装依赖
echo "📦 安装Python依赖..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. 配置环境变量
echo "⚙️ 配置环境变量..."
cp env.example .env
cat >> .env << EOF
# 数据库配置
DB_HOST=$DB_HOST
DB_PORT=$DB_PORT
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD

# Redis配置
REDIS_URL=$REDIS_URL

# 应用配置
ENV=$ENV
SECRET_KEY=$(openssl rand -hex 32)
API_PREFIX=/api/v1
EOF

# 3. 初始化数据库
echo "🗄️ 初始化数据库..."
python database/init_db.py

# 4. 启动服务
echo "🚀 启动服务..."
if [ "$ENV" = "production" ]; then
    # 生产环境使用systemd
    sudo cp scripts/orionx.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable orionx
    sudo systemctl start orionx
else
    # 开发环境直接启动
    python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
    streamlit run streamlit_app/app.py --server.port 8501 &
fi

echo "✅ 部署完成！"
```

---

## 🏗️ 详细部署

### 1. 系统准备

#### 安装PostgreSQL
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# CentOS/RHEL
sudo yum install postgresql-server postgresql-contrib
sudo postgresql-setup initdb
sudo systemctl enable postgresql
sudo systemctl start postgresql

# 创建数据库和用户
sudo -u postgres psql
CREATE DATABASE orionx;
CREATE USER orionx_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE orionx TO orionx_user;
\q
```

#### 安装Redis
```bash
# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl enable redis-server
sudo systemctl start redis-server

# CentOS/RHEL
sudo yum install redis
sudo systemctl enable redis
sudo systemctl start redis
```

#### 安装Python依赖
```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置系统

#### 环境变量配置
```bash
# .env 文件
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=orionx
DB_USER=orionx_user
DB_PASSWORD=your_password

# Redis配置
REDIS_URL=redis://localhost:6379

# 应用配置
ENV=production
SECRET_KEY=your_secret_key_here
API_PREFIX=/api/v1

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/orionx.log

# 性能配置
MAX_WORKERS=4
WORKER_TIMEOUT=30
```

#### 数据库初始化
```bash
# 运行数据库初始化脚本
python database/init_db.py

# 验证数据库连接
python -c "
from backend.database.connection import db_manager
with db_manager.get_cursor() as cur:
    cur.execute('SELECT version()')
    print('数据库连接成功:', cur.fetchone())
"
```

### 3. 启动服务

#### 开发环境启动
```bash
# 启动后端
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 启动前端（新终端）
streamlit run streamlit_app/app.py --server.port 8501
```

#### 生产环境启动
```bash
# 使用Gunicorn启动后端
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# 使用systemd管理服务
sudo cp scripts/orionx.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable orionx
sudo systemctl start orionx
```

---

## 🐳 Docker部署

### Docker Compose配置
```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: orionx
      POSTGRES_USER: orionx_user
      POSTGRES_PASSWORD: your_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U orionx_user -d orionx"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DB_HOST=postgres
      - DB_PORT=5432
      - DB_NAME=orionx
      - DB_USER=orionx_user
      - DB_PASSWORD=your_password
      - REDIS_URL=redis://redis:6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./logs:/app/logs
      - ./data:/app/data

  frontend:
    build: .
    command: streamlit run streamlit_app/app.py --server.port 8501 --server.address 0.0.0.0
    ports:
      - "8501:8501"
    environment:
      - BACKEND_URL=http://backend:8000
    depends_on:
      - backend

volumes:
  postgres_data:
  redis_data:
```

### Dockerfile
```dockerfile
# Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建日志目录
RUN mkdir -p logs

# 暴露端口
EXPOSE 8000 8501

# 启动命令
CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 部署命令
```bash
# 构建和启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 清理数据
docker-compose down -v
```

---

## ☸️ Kubernetes部署

### 命名空间配置
```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: orionx
```

### 配置映射
```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: orionx-config
  namespace: orionx
data:
  DB_HOST: postgres-service
  DB_PORT: "5432"
  DB_NAME: orionx
  REDIS_URL: redis://redis-service:6379
  ENV: production
```

### 密钥配置
```yaml
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: orionx-secret
  namespace: orionx
type: Opaque
data:
  DB_PASSWORD: eW91cl9wYXNzd29yZA==  # base64编码
  SECRET_KEY: eW91cl9zZWNyZXRfa2V5  # base64编码
```

### 后端部署
```yaml
# backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orionx-backend
  namespace: orionx
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orionx-backend
  template:
    metadata:
      labels:
        app: orionx-backend
    spec:
      containers:
      - name: backend
        image: orionx:latest
        ports:
        - containerPort: 8000
        env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: orionx-secret
              key: DB_PASSWORD
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: orionx-secret
              key: SECRET_KEY
        envFrom:
        - configMapRef:
            name: orionx-config
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: orionx-backend-service
  namespace: orionx
spec:
  selector:
    app: orionx-backend
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```

### 前端部署
```yaml
# frontend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orionx-frontend
  namespace: orionx
spec:
  replicas: 2
  selector:
    matchLabels:
      app: orionx-frontend
  template:
    metadata:
      labels:
        app: orionx-frontend
    spec:
      containers:
      - name: frontend
        image: orionx:latest
        command: ["streamlit", "run", "streamlit_app/app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
        ports:
        - containerPort: 8501
        env:
        - name: BACKEND_URL
          value: "http://orionx-backend-service:8000"
        resources:
          requests:
            memory: "256Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "250m"
---
apiVersion: v1
kind: Service
metadata:
  name: orionx-frontend-service
  namespace: orionx
spec:
  selector:
    app: orionx-frontend
  ports:
  - port: 8501
    targetPort: 8501
  type: ClusterIP
```

### 数据库部署
```yaml
# postgres-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
  namespace: orionx
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15
        env:
        - name: POSTGRES_DB
          value: orionx
        - name: POSTGRES_USER
          value: orionx_user
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: orionx-secret
              key: DB_PASSWORD
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
      volumes:
      - name: postgres-storage
        persistentVolumeClaim:
          claimName: postgres-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: postgres-service
  namespace: orionx
spec:
  selector:
    app: postgres
  ports:
  - port: 5432
    targetPort: 5432
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-pvc
  namespace: orionx
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
```

### 部署命令
```bash
# 创建命名空间
kubectl apply -f namespace.yaml

# 部署配置
kubectl apply -f configmap.yaml
kubectl apply -f secret.yaml

# 部署数据库
kubectl apply -f postgres-deployment.yaml

# 部署应用
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml

# 检查部署状态
kubectl get pods -n orionx
kubectl get services -n orionx
```

---

## ⚙️ 配置管理

### 环境变量配置
```bash
# 生产环境配置
export ENV=production
export DB_HOST=your-db-host
export DB_PORT=5432
export DB_NAME=orionx
export DB_USER=orionx_user
export DB_PASSWORD=your_secure_password
export REDIS_URL=redis://your-redis-host:6379
export SECRET_KEY=your_secret_key_here
export API_PREFIX=/api/v1
export LOG_LEVEL=INFO
export MAX_WORKERS=4
```

### 配置文件
```yaml
# config/production.yaml
database:
  host: ${DB_HOST}
  port: ${DB_PORT}
  name: ${DB_NAME}
  user: ${DB_USER}
  password: ${DB_PASSWORD}
  pool_size: 20
  max_overflow: 30

redis:
  url: ${REDIS_URL}
  max_connections: 100

app:
  env: ${ENV}
  secret_key: ${SECRET_KEY}
  api_prefix: ${API_PREFIX}
  log_level: ${LOG_LEVEL}
  max_workers: ${MAX_WORKERS}

ofac:
  update_frequency: daily
  auto_update: true
  backup_retention_days: 30

monitoring:
  enabled: true
  metrics_interval: 60
  alert_thresholds:
    cpu: 80
    memory: 85
    disk: 90
```

---

## 📊 监控告警

### 系统监控
```bash
# 安装监控工具
pip install prometheus-client psutil

# 配置监控
# 在backend/main.py中添加监控端点
@app.get("/metrics")
async def metrics():
    return generate_metrics()
```

### 日志配置
```python
# 日志配置
import logging
from loguru import logger

# 配置日志
logger.add(
    "logs/orionx.log",
    rotation="1 day",
    retention="30 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}"
)
```

### 健康检查
```bash
# 健康检查脚本
#!/bin/bash
# health_check.sh

# 检查后端服务
curl -f http://localhost:8000/api/v1/health || exit 1

# 检查前端服务
curl -f http://localhost:8501 || exit 1

# 检查数据库连接
python -c "
from backend.database.connection import db_manager
with db_manager.get_cursor() as cur:
    cur.execute('SELECT 1')
" || exit 1

# 检查Redis连接
redis-cli ping || exit 1

echo "所有服务健康"
```

---

## 💾 备份恢复

### 数据库备份
```bash
#!/bin/bash
# backup.sh - 数据库备份脚本

BACKUP_DIR="/backups/orionx"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/orionx_$DATE.sql"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据库
pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME > $BACKUP_FILE

# 压缩备份文件
gzip $BACKUP_FILE

# 删除7天前的备份
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete

echo "备份完成: $BACKUP_FILE.gz"
```

### 数据恢复
```bash
#!/bin/bash
# restore.sh - 数据恢复脚本

BACKUP_FILE=$1

if [ -z "$BACKUP_FILE" ]; then
    echo "用法: $0 <备份文件>"
    exit 1
fi

# 解压备份文件
gunzip -c $BACKUP_FILE | psql -h $DB_HOST -U $DB_USER -d $DB_NAME

echo "数据恢复完成"
```

### 自动备份
```bash
# 添加到crontab
# 每天凌晨2点备份
0 2 * * * /path/to/backup.sh

# 每周日备份并发送到远程存储
0 3 * * 0 /path/to/backup.sh && rsync -av /backups/ user@remote:/backups/
```

---

## 🔧 故障排除

### 常见问题

#### 1. 数据库连接失败
```bash
# 检查PostgreSQL服务
sudo systemctl status postgresql

# 检查数据库连接
psql -h localhost -U orionx_user -d orionx

# 检查防火墙
sudo ufw status
```

#### 2. Redis连接失败
```bash
# 检查Redis服务
sudo systemctl status redis

# 测试Redis连接
redis-cli ping

# 检查Redis配置
redis-cli config get "*"
```

#### 3. 端口冲突
```bash
# 检查端口占用
netstat -tlnp | grep :8000
netstat -tlnp | grep :8501

# 杀死占用进程
sudo kill -9 <PID>
```

#### 4. 内存不足
```bash
# 检查内存使用
free -h
top -o %MEM

# 优化内存使用
export PYTHONHASHSEED=0
export MALLOC_TRIM_THRESHOLD_=131072
```

### 日志分析
```bash
# 查看应用日志
tail -f logs/orionx.log

# 查看系统日志
journalctl -u orionx -f

# 查看错误日志
grep ERROR logs/orionx.log
```

### 性能调优
```bash
# 数据库性能调优
# 在PostgreSQL配置中调整
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB

# 应用性能调优
# 调整工作进程数
export MAX_WORKERS=4

# 调整连接池大小
export DB_POOL_SIZE=20
export DB_MAX_OVERFLOW=30
```

---

## 📚 相关文档

- [API文档](API_DOCUMENTATION.md) - 完整的API参考
- [配置管理](CONFIGURATION.md) - 系统配置说明
- [监控告警](MONITORING.md) - 监控配置指南
- [故障排除](TROUBLESHOOTING.md) - 常见问题解决

---

**部署指南版本**: v2.0.0  
**最后更新**: 2025-10-16  
**维护团队**: OrionX开发团队
