# OrionX API 设计文档

## 概述

OrionX 采用前后端分离架构：
- **后端**: FastAPI + PostgreSQL
- **前端**: Streamlit (作为 API 客户端)
- **通信**: RESTful API (JSON)

## API 设计原则

1. **OpenAPI 优先**: 先定义 OpenAPI 规范，再实现接口
2. **语义化命名**: 使用清晰的资源名称和动词
3. **统一响应格式**: 成功/失败都遵循标准格式
4. **错误处理**: 明确的错误码和错误信息
5. **安全性**: 敏感数据脱敏，不暴露内部实现

## 核心 API 模块

### 1. OFAC 数据管理 API

#### 1.1 下载 OFAC 数据
```
POST /api/v1/ofac/download
```

**请求体**:
```json
{
  "data_type": "sdn_enhanced",  // sdn_enhanced | sdn_advanced | consolidated
  "validate": true,              // 是否进行 XSD 验证
  "auto_load": true              // 下载后自动解析入库
}
```

**响应**:
```json
{
  "status": "success",
  "data": {
    "download_id": 123,
    "file_name": "SDN_ENHANCED.XML",
    "file_size": 103741824,
    "md5_hash": "abc123...",
    "download_time": "2025-10-15T10:30:00Z",
    "record_count": 12500,
    "validation_status": "passed"
  },
  "message": "OFAC数据下载成功"
}
```

#### 1.2 查询下载历史
```
GET /api/v1/ofac/downloads?page=1&limit=20
```

**响应**:
```json
{
  "status": "success",
  "data": {
    "total": 100,
    "page": 1,
    "limit": 20,
    "downloads": [
      {
        "id": 123,
        "file_name": "SDN_ENHANCED.XML",
        "file_size": 103741824,
        "download_time": "2025-10-15T10:30:00Z",
        "status": "success",
        "record_count": 12500
      }
    ]
  }
}
```

#### 1.3 验证 OFAC 数据
```
POST /api/v1/ofac/validate
```

**请求体**:
```json
{
  "file_path": "/data/ofac/SDN_ENHANCED.XML",
  "validation_type": "xsd"  // xsd | integrity | both
}
```

#### 1.4 解析并入库
```
POST /api/v1/ofac/ingest
```

**请求体**:
```json
{
  "file_path": "/data/ofac/SDN_ENHANCED.XML",
  "clear_existing": false  // 是否清空现有数据
}
```

### 2. 制裁筛查 API

#### 2.1 执行筛查
```
POST /api/v1/screening/check
```

**请求体**:
```json
{
  "customer": {
    "name": "John DOE",
    "type": "individual",  // individual | entity | vessel
    "date_of_birth": "1980-01-01",
    "nationality": "United States",
    "id_number": "A1234567",
    "address": "123 Main St, New York"
  },
  "screening_config": {
    "match_threshold": 85,
    "enable_fuzzy": true,
    "enable_phonetic": true,
    "check_50_percent_rule": true
  }
}
```

**响应**:
```json
{
  "status": "success",
  "data": {
    "screening_id": "SCR-2025-001",
    "customer_name": "John DOE",
    "screening_time": "2025-10-15T10:30:00Z",
    "risk_level": "HIGH",  // CLEAR | LOW | MEDIUM | HIGH | CRITICAL
    "match_found": true,
    "matches": [
      {
        "sdn_uid": 12345,
        "sdn_name": "JOHN DOE",
        "match_score": 95.5,
        "match_type": "exact_name",
        "sdn_type": "individual",
        "programs": ["SDGT", "IFSR"],
        "additional_info": {
          "date_of_birth": "1980-01-01",
          "nationality": "Syria"
        }
      }
    ],
    "fifty_percent_check": {
      "applicable": false,
      "blocked_ownership": []
    }
  }
}
```

#### 2.2 查询筛查历史
```
GET /api/v1/screening/history?page=1&limit=20&risk_level=HIGH
```

#### 2.3 批量筛查
```
POST /api/v1/screening/batch
```

**请求体**:
```json
{
  "customers": [
    {"name": "John DOE", "type": "individual"},
    {"name": "ACME Corp", "type": "entity"}
  ],
  "screening_config": {
    "match_threshold": 85
  }
}
```

### 3. 数据库查询 API

#### 3.1 查询 SDN 条目
```
GET /api/v1/sdn/entries?page=1&limit=20&search=John&type=individual
```

#### 3.2 获取 SDN 详情
```
GET /api/v1/sdn/entries/{uid}
```

**响应**:
```json
{
  "status": "success",
  "data": {
    "uid": 12345,
    "first_name": "JOHN",
    "last_name": "DOE",
    "sdn_type": "individual",
    "programs": ["SDGT"],
    "aliases": [...],
    "addresses": [...],
    "nationalities": [...],
    "dates_of_birth": [...]
  }
}
```

#### 3.3 查询数据库统计
```
GET /api/v1/database/stats
```

**响应**:
```json
{
  "status": "success",
  "data": {
    "total_sdn_entries": 12500,
    "last_update": "2025-10-15T10:30:00Z",
    "entries_by_type": {
      "individual": 8500,
      "entity": 3500,
      "vessel": 500
    },
    "entries_by_program": {
      "SDGT": 5000,
      "IFSR": 3000,
      "UKRAINE-EO13662": 2500
    }
  }
}
```

### 4. 系统管理 API

#### 4.1 健康检查
```
GET /api/v1/health
```

**响应**:
```json
{
  "status": "healthy",
  "database": "connected",
  "version": "1.0.0",
  "uptime": 3600
}
```

#### 4.2 系统配置
```
GET /api/v1/config
```

#### 4.3 触发自动更新
```
POST /api/v1/scheduler/trigger
```

## 统一响应格式

### 成功响应
```json
{
  "status": "success",
  "data": { ... },
  "message": "操作成功"
}
```

### 错误响应
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "请求参数验证失败",
    "details": {
      "field": "name",
      "reason": "name字段不能为空"
    }
  }
}
```

## 错误码定义

| 错误码 | HTTP状态码 | 说明 |
|--------|-----------|------|
| VALIDATION_ERROR | 400 | 请求参数验证失败 |
| NOT_FOUND | 404 | 资源不存在 |
| DOWNLOAD_FAILED | 500 | OFAC数据下载失败 |
| PARSE_FAILED | 500 | 数据解析失败 |
| DATABASE_ERROR | 500 | 数据库操作失败 |
| INTERNAL_ERROR | 500 | 内部服务器错误 |

## 安全考虑

1. **数据脱敏**: 日志中不记录完整的客户信息
2. **访问控制**: 敏感接口需要认证（后续添加）
3. **限流**: 防止API滥用
4. **HTTPS**: 生产环境必须使用HTTPS
5. **CORS**: 配置合适的跨域策略

## 性能优化

1. **分页**: 所有列表接口支持分页
2. **缓存**: 对静态数据（如SDN列表）使用Redis缓存
3. **异步处理**: 长时间操作（如下载、筛查）使用后台任务
4. **索引**: PostgreSQL 关键字段建立索引

## 版本控制

- 当前版本: v1
- API 路径: `/api/v1/...`
- 向后兼容: 保持旧版本至少6个月

