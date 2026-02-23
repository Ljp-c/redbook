# 小红书热门话题分析平台 - API 接口文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API 前缀**: `/api/v1`
- **完整地址**: `http://localhost:8000/api/v1`
- **Swagger 文档**: `http://localhost:8000/docs`

## 响应格式

所有接口返回统一格式：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "uuid-string",
    "updated_at": "2024年1月15日 14:30:00"
  }
}
```

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证（Token无效或过期） |
| 403 | 无权限（账号被禁用） |
| 404 | 资源不存在 |
| 422 | 参数验证失败 |
| 429 | 请求过于频繁（限流） |
| 500 | 服务器内部错误 |

## 认证方式

使用 Bearer Token 认证：

```
Authorization: Bearer <access_token>
```

---

## 一、认证接口

### 1. 用户注册

**POST** `/api/v1/auth/register`

#### 请求参数

```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "123456"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名，3-50字符 |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码，至少6位 |

#### 响应示例

```json
{
  "code": 200,
  "message": "注册成功",
  "data": {
    "user_id": 1,
    "username": "testuser"
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "uuid-string"
  }
}
```

#### 错误响应

```json
{
  "code": 400,
  "message": "用户名已被注册",
  "data": null,
  "meta": {...}
}
```

---

### 2. 用户登录

**POST** `/api/v1/auth/login`

#### 请求参数

```json
{
  "username": "testuser",
  "password": "123456"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |

#### 响应示例

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": {
      "id": 1,
      "username": "testuser",
      "email": "test@example.com"
    }
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "uuid-string"
  }
}
```

---

## 二、话题接口

### 1. 获取热门话题列表

**GET** `/api/v1/topics/hot`

#### 请求头

```
Authorization: Bearer <token>
```

#### 查询参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| search | string | 否 | - | 搜索关键词（话题名称/标签） |
| category | string | 否 | - | 分类筛选，如"美妆护肤" |
| time_range | string | 否 | "30d" | 时间范围：7d/30d/90d |
| page | int | 否 | 1 | 页码 |
| page_size | int | 否 | 50 | 每页数量，最大100 |

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "topics": [
      {
        "id": 1,
        "rank": 1,
        "topic_name": "#早C晚A护肤法",
        "topic_tag": "护肤",
        "category": "美妆护肤",
        "heat_value": "2.8M",
        "heat_value_raw": 2800000,
        "note_count": "156.8K",
        "note_count_raw": 156800,
        "growth_rate": 12.5,
        "weekly_growth_rate": 28.3,
        "trend_data": [
          {"date": "2024-01-01", "value": 2500000},
          {"date": "2024-01-02", "value": 2600000},
          ...
        ]
      }
    ],
    "total": 1000
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "uuid-string",
    "updated_at": "2024年1月15日 14:30:00"
  }
}
```

---

### 2. 获取话题详情

**GET** `/api/v1/topics/{topic_id}`

#### 请求头

```
Authorization: Bearer <token>
```

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| topic_id | int | 是 | 话题ID |

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "topic_name": "#早C晚A护肤法",
    "topic_tag": "护肤",
    "category": "美妆护肤",
    "created_at": "2024年1月1日 10:00:00",
    "current_heat": "2.8M",
    "current_heat_raw": 2800000,
    "note_count": "156.8K",
    "note_count_raw": 156800,
    "daily_growth_rate": 12.5,
    "weekly_growth_rate": 28.3,
    "trend_data": [
      {"date": "2024-01-01", "value": 2500000},
      {"date": "2024-01-02", "value": 2600000},
      ...
    ],
    "updated_at": "2024年1月15日 14:30:00"
  },
  "meta": {...}
}
```

---

### 3. 获取分类列表

**GET** `/api/v1/topics/categories`

#### 请求头

```
Authorization: Bearer <token>
```

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "categories": [
      {
        "name": "美妆护肤",
        "topic_count": 150,
        "total_heat": "15.2M"
      },
      {
        "name": "时尚穿搭",
        "topic_count": 120,
        "total_heat": "12.8M"
      }
    ]
  },
  "meta": {...}
}
```

---

## 三、导出接口

### 导出话题数据

**GET** `/api/v1/export/topics`

#### 请求头

```
Authorization: Bearer <token>
```

#### 查询参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| topic_ids | array[int] | 否 | - | 指定话题ID列表，空则导出前100 |
| time_range | string | 否 | "30d" | 时间范围：7d/30d/90d |

#### 限流

- 每用户每分钟最多 5 次

#### 响应

返回 TXT 文件下载，Content-Type: `text/plain; charset=utf-8`

#### 文件内容示例

```
小红书热门话题数据导出

导出时间: 2024年1月15日 14:30:00
时间范围: 近30天

==================================================

排名 | 话题名称 | 分类 | 当前热度 | 笔记数 | 日增长率 | 周增长率
-----------------------------------------------------------------
#1 | #早C晚A护肤法 | 美妆护肤 | 2.8M | 156.8K | +12.5% | +28.3%
#2 | #秋冬穿搭 | 时尚穿搭 | 2.5M | 142.3K | +8.3% | +15.2%
...

==================================================
数据来源: 小红书平台
```

---

## 四、爬虫接口

### 1. 手动触发爬取

**POST** `/api/v1/crawl/start`

#### 请求头

```
Authorization: Bearer <token>
```

#### 请求体

```json
{
  "category": "美妆护肤"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category | string | 否 | 指定分类，null表示全部 |

#### 限流

- 每用户每小时最多 3 次

#### 响应示例

```json
{
  "code": 200,
  "message": "爬取任务已启动",
  "data": {
    "task_id": "crawl_1705312800",
    "status": "running",
    "start_time": "2024-01-15T14:30:00Z",
    "estimated_duration": "约2分钟"
  },
  "meta": {...}
}
```

---

### 2. 查询爬取状态

**GET** `/api/v1/crawl/status/{task_id}`

#### 请求头

```
Authorization: Bearer <token>
```

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 任务ID |

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "crawl_1705312800",
    "status": "success",
    "start_time": "2024-01-15T14:30:00Z",
    "end_time": "2024-01-15T14:32:00Z",
    "topics_count": 150,
    "error_message": null
  },
  "meta": {...}
}
```

状态说明：
- `pending` - 等待中
- `running` - 运行中
- `success` - 成功
- `failed` - 失败

---

## 前端对接示例

### 1. 登录获取 Token

```javascript
// 登录
const login = async (username, password) => {
  const response = await fetch('http://localhost:8000/api/v1/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ username, password })
  });
  
  const data = await response.json();
  
  if (data.code === 200) {
    // 保存 token
    localStorage.setItem('token', data.data.access_token);
    return data.data.user;
  } else {
    throw new Error(data.message);
  }
};
```

### 2. 获取话题列表

```javascript
// 获取热门话题
const getHotTopics = async (params = {}) => {
  const token = localStorage.getItem('token');
  
  const queryParams = new URLSearchParams({
    page: params.page || 1,
    page_size: params.pageSize || 50,
    time_range: params.timeRange || '30d',
    ...params.search && { search: params.search },
    ...params.category && { category: params.category }
  });
  
  const response = await fetch(
    `http://localhost:8000/api/v1/topics/hot?${queryParams}`,
    {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    }
  );
  
  const data = await response.json();
  return data.data;
};
```

### 3. 导出数据

```javascript
// 导出话题数据
const exportTopics = async () => {
  const token = localStorage.getItem('token');
  
  const response = await fetch(
    'http://localhost:8000/api/v1/export/topics?time_range=30d',
    {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    }
  );
  
  // 下载文件
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'xhs_topics_export.txt';
  a.click();
};
```

---

## 注意事项

1. **Token 有效期**: 24小时，过期后需要重新登录
2. **限流保护**: 
   - 导出：每用户每分钟 5 次
   - 爬虫：每用户每小时 3 次
3. **缓存策略**:
   - 热门话题列表：缓存 5 分钟
   - 分类列表：缓存 1 小时
   - 话题详情：缓存 10 分钟
4. **CORS**: 已配置允许 `localhost:3000` 和 `localhost:5173`
