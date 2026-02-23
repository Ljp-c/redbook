# 📚 小红书热门话题分析平台 - API 使用文档

> 版本: 2.0  
> 更新日期: 2026-02-11  
> 适用于前端开发人员对接使用

---

## 📋 目录

1. [基础信息](#基础信息)
2. [认证方式](#认证方式)
3. [认证接口](#认证接口)
4. [话题接口](#话题接口)
5. [爬虫接口](#爬虫接口)
6. [导出接口](#导出接口)
7. [前端对接示例](#前端对接示例)
8. [常见问题](#常见问题)

---

## 基础信息

### Base URL

```
http://localhost:8000/api/v1
```

### 完整地址示例

```
http://localhost:8000/api/v1/topics/hot
```

### API 文档地址

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 响应格式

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

### 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证（Token 无效或过期） |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 422 | 参数验证失败 |
| 429 | 请求过于频繁（限流） |
| 500 | 服务器内部错误 |

---

## 认证方式

使用 Bearer Token 认证：

```
Authorization: Bearer <access_token>
```

### Token 有效期

- **有效期**: 24 小时
- **过期后**: 需要重新登录获取新 Token

---

## 认证接口

### 1. 用户注册

**请求**

```http
POST /api/v1/auth/register
Content-Type: application/json
```

**请求体**

```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "123456"
}
```

**字段说明**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名，3-50 字符 |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码，至少 6 位 |

**响应示例**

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
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

**错误响应**

```json
{
  "code": 400,
  "message": "用户名已被注册",
  "data": null,
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440001"
  }
}
```

---

### 2. 用户登录

**请求**

```http
POST /api/v1/auth/login
Content-Type: application/json
```

**请求体**

```json
{
  "username": "testuser",
  "password": "123456"
}
```

**字段说明**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |

**响应示例**

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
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
    "request_id": "550e8400-e29b-41d4-a716-446655440002"
  }
}
```

---

### 3. 获取当前用户信息

**请求**

```http
GET /api/v1/auth/me
Authorization: Bearer <token>
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440003"
  }
}
```

---

## 话题接口

### 1. 获取热门话题列表

**请求**

```http
GET /api/v1/topics/hot
Authorization: Bearer <token>
```

**查询参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| search | string | 否 | - | 搜索关键词（话题名称/标签） |
| category | string | 否 | - | 分类筛选，如"美妆护肤" |
| time_range | string | 否 | "30d" | 时间范围：7d/30d/90d |
| page | int | 否 | 1 | 页码 |
| page_size | int | 否 | 50 | 每页数量，最大 100 |

**请求示例**

```http
GET /api/v1/topics/hot?page=1&page_size=20&category=美妆护肤
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

**响应示例**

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
          {"date": "2024-01-09", "value": 2500000},
          {"date": "2024-01-10", "value": 2600000},
          {"date": "2024-01-11", "value": 2700000},
          {"date": "2024-01-12", "value": 2650000},
          {"date": "2024-01-13", "value": 2750000},
          {"date": "2024-01-14", "value": 2780000},
          {"date": "2024-01-15", "value": 2800000}
        ]
      }
    ],
    "total": 1000
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440004",
    "updated_at": "2024年1月15日 14:30:00"
  }
}
```

---

### 2. 获取话题详情

**请求**

```http
GET /api/v1/topics/{topic_id}
Authorization: Bearer <token>
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| topic_id | int | 是 | 话题 ID |

**请求示例**

```http
GET /api/v1/topics/1
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

**响应示例**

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
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440005"
  }
}
```

---

### 3. 获取分类列表

**请求**

```http
GET /api/v1/topics/categories/list
Authorization: Bearer <token>
```

**响应示例**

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
      },
      {
        "name": "美食探店",
        "topic_count": 100,
        "total_heat": "10.5M"
      }
    ]
  },
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440006"
  }
}
```

---

### 4. 获取话题趋势数据

**请求**

```http
GET /api/v1/topics/{topic_id}/trends?days=30
Authorization: Bearer <token>
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| topic_id | int | 是 | 话题 ID |

**查询参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| days | int | 否 | 30 | 天数，1-365 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {"date": "2024-01-01", "value": 2500000},
    {"date": "2024-01-02", "value": 2600000},
    {"date": "2024-01-03", "value": 2550000},
    ...
  ],
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440007"
  }
}
```

---

## 爬虫接口

### 1. 手动触发爬取

**请求**

```http
POST /api/v1/crawler/start
Authorization: Bearer <token>
Content-Type: application/json
```

**请求体**

```json
{
  "category": "美妆护肤"
}
```

**字段说明**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category | string | 否 | 指定分类，null 表示全部 |

**限流**: 每用户每小时最多 3 次

**响应示例**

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
  "meta": {
    "server_time": "2024-01-15T14:30:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440008"
  }
}
```

---

### 2. 查询爬取状态

**请求**

```http
GET /api/v1/crawler/status/{task_id}
Authorization: Bearer <token>
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 任务 ID |

**响应示例**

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
  "meta": {
    "server_time": "2024-01-15T14:32:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440009"
  }
}
```

**状态说明**

- `pending` - 等待中
- `running` - 运行中
- `success` - 成功
- `failed` - 失败

---

## 导出接口

### 导出话题数据

**请求**

```http
GET /api/v1/export/topics?time_range=30d
Authorization: Bearer <token>
```

**查询参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| topic_ids | array[int] | 否 | - | 指定话题 ID 列表，空则导出前 100 |
| time_range | string | 否 | "30d" | 时间范围：7d/30d/90d |

**限流**: 每用户每分钟最多 5 次

**响应**: 返回 TXT 文件下载

**文件内容示例**

```
小红书热门话题数据导出
导出时间: 2024年1月15日 14:30:00
时间范围: 近30天
================================================================================

排名   | 话题名称                      | 分类       | 热度       | 笔记数     | 日增长率   | 周增长率  
----------------------------------------------------------------------------------------------------
#1     | #早C晚A护肤法                 | 美妆护肤   | 2.8M       | 156.8K     | +12.5%     | +28.3%    
#2     | #秋冬穿搭                     | 时尚穿搭   | 2.5M       | 142.3K     | +8.3%      | +15.2%    
...

================================================================================
数据来源: 小红书平台
导出用户: testuser
```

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

---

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

---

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

### 4. Vue 3 完整示例

```vue
<template>
  <div class="topic-list">
    <h1>热门话题</h1>
    
    <!-- 搜索和筛选 -->
    <div class="filters">
      <input 
        v-model="searchKeyword" 
        @input="handleSearch"
        placeholder="搜索话题..."
      />
      <select v-model="selectedCategory" @change="fetchTopics">
        <option value="">全部分类</option>
        <option v-for="cat in categories" :key="cat.name" :value="cat.name">
          {{ cat.name }}
        </option>
      </select>
    </div>
    
    <!-- 话题列表 -->
    <div v-for="topic in topics" :key="topic.id" class="topic-item">
      <span class="rank">#{{ topic.rank }}</span>
      <h3>{{ topic.topic_name }}</h3>
      <p>{{ topic.topic_tag }}</p>
      <div class="stats">
        <span>热度: {{ topic.heat_value }}</span>
        <span>笔记: {{ topic.note_count }}</span>
        <span>日增长: +{{ topic.growth_rate }}%</span>
      </div>
    </div>
    
    <!-- 分页 -->
    <div class="pagination">
      <button @click="prevPage" :disabled="page === 1">上一页</button>
      <span>{{ page }} / {{ totalPages }}</span>
      <button @click="nextPage" :disabled="page === totalPages">下一页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const API_BASE = 'http://localhost:8000/api/v1'

// 状态
const topics = ref([])
const categories = ref([])
const searchKeyword = ref('')
const selectedCategory = ref('')
const page = ref(1)
const pageSize = ref(20)
const totalPages = ref(1)

// 获取 Token
const getToken = () => localStorage.getItem('token')

// 获取话题列表
const fetchTopics = async () => {
  const params = new URLSearchParams({
    page: page.value,
    page_size: pageSize.value,
    time_range: '30d'
  })
  
  if (searchKeyword.value) params.append('search', searchKeyword.value)
  if (selectedCategory.value) params.append('category', selectedCategory.value)
  
  const response = await fetch(`${API_BASE}/topics/hot?${params}`, {
    headers: { 'Authorization': `Bearer ${getToken()}` }
  })
  
  const result = await response.json()
  if (result.code === 200) {
    topics.value = result.data.topics
    totalPages.value = Math.ceil(result.data.total / pageSize.value)
  }
}

// 获取分类列表
const fetchCategories = async () => {
  const response = await fetch(`${API_BASE}/topics/categories/list`, {
    headers: { 'Authorization': `Bearer ${getToken()}` }
  })
  
  const result = await response.json()
  if (result.code === 200) {
    categories.value = result.data.categories
  }
}

// 搜索
const handleSearch = () => {
  page.value = 1
  fetchTopics()
}

// 分页
const prevPage = () => {
  if (page.value > 1) {
    page.value--
    fetchTopics()
  }
}

const nextPage = () => {
  if (page.value < totalPages.value) {
    page.value++
    fetchTopics()
  }
}

onMounted(() => {
  fetchTopics()
  fetchCategories()
})
</script>
```

---

## 常见问题

### Q1: Token 过期怎么办？

Token 有效期为 24 小时，过期后需要重新登录：

```javascript
// 检查 Token 是否过期
const checkToken = () => {
  const token = localStorage.getItem('token');
  if (!token) {
    // 跳转到登录页
    router.push('/login');
    return false;
  }
  return true;
};
```

### Q2: 如何处理 401 错误？

```javascript
// 统一处理响应
const handleResponse = async (response) => {
  const data = await response.json();
  
  if (data.code === 401) {
    // Token 过期，清除并跳转登录
    localStorage.removeItem('token');
    window.location.href = '/login';
    return;
  }
  
  return data;
};
```

### Q3: CORS 跨域问题？

后端已配置允许跨域：

```python
# 允许的前端地址
allow_origins=[
    "http://localhost:3000",
    "http://localhost:5173",
]
```

### Q4: 限流提示？

- **导出**: 每用户每分钟 5 次
- **爬虫**: 每用户每小时 3 次

超过限制会返回 429 错误：

```json
{
  "code": 429,
  "message": "请求过于频繁，请稍后再试",
  "data": null,
  "meta": {...}
}
```

---

## 更新日志

### v2.0 (2026-02-11)
- ✅ 添加用户认证系统（注册/登录/Token）
- ✅ 添加数据导出功能
- ✅ 统一响应格式（code/message/data/meta）
- ✅ 添加限流保护
- ✅ 完善前端对接示例

---

**文档版本**: 2.0  
**最后更新**: 2026-02-11  
**作者**: Assistant
