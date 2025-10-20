# OrionX API 文档

> 🚀 **OrionX 反洗钱合规管理系统 RESTful API 完整文档**  
> 📡 **基于 FastAPI 构建的高性能 API 服务**

---

## 📋 目录

- [API概览](#api概览)
- [认证授权](#认证授权)
- [OFAC数据API](#ofac数据api)
- [筛查API](#筛查api)
- [系统API](#系统api)
- [性能监控API](#性能监控api)
- [审计日志API](#审计日志api)
- [用户认证API](#用户认证api)
- [缓存管理API](#缓存管理api)
- [错误处理](#错误处理)
- [示例代码](#示例代码)

---

## 🌐 API概览

### 基础信息
- **基础URL**: `http://localhost:8000`
- **API版本**: `v1`
- **API前缀**: `/api/v1`
- **文档地址**: `http://localhost:8000/docs`
- **ReDoc地址**: `http://localhost:8000/redoc`

### 技术特性
- ✅ **异步处理** - 基于 FastAPI 的高性能异步API
- ✅ **自动文档** - OpenAPI 3.0 规范自动生成
- ✅ **数据验证** - Pydantic 模型自动验证
- ✅ **类型提示** - 完整的 Python 类型提示
- ✅ **错误处理** - 统一的错误响应格式
- ✅ **认证授权** - JWT 令牌认证
- ✅ **缓存支持** - Redis 缓存集成

---

## 🔐 认证授权

### JWT令牌认证
所有需要认证的API都需要在请求头中包含JWT令牌：

```http
Authorization: Bearer <your_jwt_token>
```

### 权限级别
- **admin** - 管理员权限，所有操作
- **screener** - 筛查员权限，筛查相关操作
- **auditor** - 审计员权限，审计相关操作
- **user** - 普通用户权限，基础操作

---

## 📊 OFAC数据API

### 获取OFAC数据源列表
```http
GET /api/v1/ofac/sources
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "sources": [
      {
        "id": "sdn_enhanced",
        "name": "SDN Enhanced List",
        "url": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.ZIP",
        "enabled": true,
        "last_updated": "2025-10-16T10:30:00Z"
      }
    ]
  }
}
```

### 下载OFAC数据
```http
POST /api/v1/ofac/download
Content-Type: application/json

{
  "source_id": "sdn_enhanced",
  "force_download": false
}
```

### 获取下载历史
```http
GET /api/v1/ofac/downloads?page=1&limit=20
```

### 获取数据统计
```http
GET /api/v1/ofac/stats
```

---

## 🔍 筛查API

### 单次筛查
```http
POST /api/v1/screening/check
Content-Type: application/json

{
  "name": "JOHN SMITH",
  "additional_info": {
    "date_of_birth": "1980-01-01",
    "nationality": "US"
  },
  "screening_config": {
    "thresholds": {
      "exact": 100,
      "fuzzy": 85
    }
  }
}
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "screening_id": "scr_123456",
    "matches_found": 2,
    "risk_level": "HIGH",
    "matches": [
      {
        "uid": "12345",
        "name": "JOHN SMITH",
        "score": 95,
        "match_type": "exact",
        "details": {
          "programs": ["SDNTK"],
          "addresses": ["123 Main St, New York, NY"]
        }
      }
    ],
    "processing_time": 0.5
  }
}
```

### 批量筛查
```http
POST /api/v1/screening/batch
Content-Type: application/json

{
  "customers": [
    {
      "name": "JOHN SMITH",
      "type": "individual"
    },
    {
      "name": "ACME CORP",
      "type": "entity"
    }
  ],
  "include_fifty_percent_rule": true,
  "max_workers": 5
}
```

### 50%规则检查
```http
POST /api/v1/screening/fifty-percent-rule
Content-Type: application/json

{
  "entity_name": "ACME CORP",
  "entity_type": "entity"
}
```

### 获取筛查历史
```http
GET /api/v1/screening/history?page=1&limit=20&risk_level=HIGH
```

---

## 🏢 系统API

### 健康检查
```http
GET /api/v1/health
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "status": "healthy",
    "timestamp": "2025-10-16T10:30:00Z",
    "version": "2.0.0",
    "uptime": 86400
  }
}
```

### 数据库统计
```http
GET /api/v1/database/stats
```

### 系统信息
```http
GET /api/v1/system/info
```

---

## 📈 性能监控API

### 获取性能指标
```http
GET /api/v1/performance/metrics?hours=24
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "cpu_percent": 45.2,
    "memory_percent": 67.8,
    "disk_usage": 23.4,
    "database_connections": 12,
    "cache_hit_rate": 89.5,
    "timestamp": "2025-10-16T10:30:00Z"
  }
}
```

### 获取性能历史
```http
GET /api/v1/performance/history?start_date=2025-10-15&end_date=2025-10-16
```

### 设置性能告警
```http
POST /api/v1/performance/alerts
Content-Type: application/json

{
  "cpu_threshold": 80,
  "memory_threshold": 85,
  "disk_threshold": 90,
  "enabled": true
}
```

---

## 📋 审计日志API

### 获取审计日志
```http
GET /api/v1/audit/logs?page=1&limit=100&action=SCREENING_PERFORMED
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "logs": [
      {
        "id": 12345,
        "timestamp": "2025-10-16T10:30:00Z",
        "user_id": "user_123",
        "action": "SCREENING_PERFORMED",
        "resource_type": "customer",
        "resource_id": "JOHN SMITH",
        "risk_level": "HIGH",
        "details": {
          "matches_found": 2,
          "processing_time": 0.5
        }
      }
    ],
    "total": 1500,
    "page": 1,
    "limit": 100
  }
}
```

### 获取审计统计
```http
GET /api/v1/audit/statistics?days=30
```

### 清理旧日志
```http
POST /api/v1/audit/cleanup
Content-Type: application/json

{
  "days": 365
}
```

---

## 👤 用户认证API

### 用户登录
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "password123"
}
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "expires_in": 1800,
    "user": {
      "id": "user_123",
      "username": "admin",
      "email": "admin@example.com",
      "full_name": "Administrator",
      "is_admin": true,
      "roles": ["admin"]
    }
  }
}
```

### 用户注册
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "user@example.com",
  "password": "password123",
  "full_name": "New User"
}
```

### 获取当前用户信息
```http
GET /api/v1/auth/me
Authorization: Bearer <token>
```

### 修改密码
```http
PUT /api/v1/auth/password
Authorization: Bearer <token>
Content-Type: application/json

{
  "old_password": "oldpass123",
  "new_password": "newpass123"
}
```

---

## 💾 缓存管理API

### 获取缓存统计
```http
GET /api/v1/cache/stats
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "enabled": true,
    "connected_clients": 5,
    "used_memory": 1048576,
    "used_memory_human": "1.0MB",
    "keyspace_hits": 1500,
    "keyspace_misses": 200,
    "hit_rate": 88.2,
    "total_keys": 500
  }
}
```

### 清空缓存
```http
POST /api/v1/cache/clear
```

### 按模式清除缓存
```http
DELETE /api/v1/cache/pattern/{pattern}
```

### 获取缓存键
```http
GET /api/v1/cache/keys?pattern=*&limit=100
```

---

## ❌ 错误处理

### 错误响应格式
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "请求数据验证失败",
  "details": {
    "field": "name",
    "error": "字段不能为空"
  },
  "request_id": "req_123456"
}
```

### 常见错误码
| 错误码 | HTTP状态 | 说明 |
|--------|----------|------|
| `VALIDATION_ERROR` | 400 | 请求数据验证失败 |
| `AUTHENTICATION_ERROR` | 401 | 认证失败 |
| `AUTHORIZATION_ERROR` | 403 | 权限不足 |
| `RESOURCE_NOT_FOUND` | 404 | 资源不存在 |
| `RATE_LIMIT_ERROR` | 429 | 请求过于频繁 |
| `INTERNAL_ERROR` | 500 | 内部服务器错误 |

---

## 💻 示例代码

### Python客户端示例
```python
import httpx
import asyncio

class OrionXClient:
    def __init__(self, base_url="http://localhost:8000", token=None):
        self.base_url = base_url
        self.token = token
        self.client = httpx.AsyncClient()
    
    async def login(self, username, password):
        response = await self.client.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"username": username, "password": password}
        )
        data = response.json()
        self.token = data["data"]["access_token"]
        return data
    
    async def screen_name(self, name, additional_info=None):
        headers = {"Authorization": f"Bearer {self.token}"}
        payload = {"name": name}
        if additional_info:
            payload["additional_info"] = additional_info
        
        response = await self.client.post(
            f"{self.base_url}/api/v1/screening/check",
            json=payload,
            headers=headers
        )
        return response.json()
    
    async def batch_screen(self, customers):
        headers = {"Authorization": f"Bearer {self.token}"}
        response = await self.client.post(
            f"{self.base_url}/api/v1/screening/batch",
            json={"customers": customers},
            headers=headers
        )
        return response.json()

# 使用示例
async def main():
    client = OrionXClient()
    
    # 登录
    await client.login("admin", "password123")
    
    # 单次筛查
    result = await client.screen_name("JOHN SMITH")
    print(f"筛查结果: {result}")
    
    # 批量筛查
    customers = [
        {"name": "JOHN SMITH", "type": "individual"},
        {"name": "ACME CORP", "type": "entity"}
    ]
    batch_result = await client.batch_screen(customers)
    print(f"批量筛查结果: {batch_result}")

# 运行示例
asyncio.run(main())
```

### JavaScript客户端示例
```javascript
class OrionXClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
        this.token = null;
    }
    
    async login(username, password) {
        const response = await fetch(`${this.baseUrl}/api/v1/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        this.token = data.data.access_token;
        return data;
    }
    
    async screenName(name, additionalInfo = null) {
        const payload = { name };
        if (additionalInfo) {
            payload.additional_info = additionalInfo;
        }
        
        const response = await fetch(`${this.baseUrl}/api/v1/screening/check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.token}`
            },
            body: JSON.stringify(payload)
        });
        
        return await response.json();
    }
    
    async batchScreen(customers) {
        const response = await fetch(`${this.baseUrl}/api/v1/screening/batch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.token}`
            },
            body: JSON.stringify({ customers })
        });
        
        return await response.json();
    }
}

// 使用示例
async function main() {
    const client = new OrionXClient();
    
    // 登录
    await client.login('admin', 'password123');
    
    // 单次筛查
    const result = await client.screenName('JOHN SMITH');
    console.log('筛查结果:', result);
    
    // 批量筛查
    const customers = [
        { name: 'JOHN SMITH', type: 'individual' },
        { name: 'ACME CORP', type: 'entity' }
    ];
    const batchResult = await client.batchScreen(customers);
    console.log('批量筛查结果:', batchResult);
}

main();
```

### cURL示例
```bash
# 登录获取令牌
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password123"}' | \
  jq -r '.data.access_token')

# 执行筛查
curl -X POST "http://localhost:8000/api/v1/screening/check" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "name": "JOHN SMITH",
    "additional_info": {
      "date_of_birth": "1980-01-01",
      "nationality": "US"
    }
  }'

# 获取系统健康状态
curl -X GET "http://localhost:8000/api/v1/health"

# 获取性能指标
curl -X GET "http://localhost:8000/api/v1/performance/metrics"
```

---

## 📚 相关文档

- [部署指南](DEPLOYMENT_GUIDE.md) - 生产环境部署
- [配置管理](CONFIGURATION.md) - 系统配置说明
- [故障排除](TROUBLESHOOTING.md) - 常见问题解决
- [开发指南](DEVELOPMENT_GUIDE.md) - 开发规范

---

**API文档版本**: v2.0.0  
**最后更新**: 2025-10-16  
**维护团队**: OrionX开发团队
