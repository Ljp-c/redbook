# 📚 小红书热门话题分析平台 - API 文档

> 完整的 RESTful API 接口文档，供前端开发人员参考

---

## 🚀 快速开始

### 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **API 文档**: `http://localhost:8000/docs` (Swagger UI)
- **备用文档**: `http://localhost:8000/redoc` (ReDoc)

### 启动服务

```bash
cd backend
python main.py
```

服务将在 `http://localhost:8000` 启动

---

## 📖 接口概览

| 模块 | 路径 | 说明 |
|------|------|------|
| 话题管理 | `/topics` | 话题的 CRUD 操作 |
| 爬虫任务 | `/crawler` | 启动爬取任务 |
| 数据统计 | `/stats` | 各类统计数据 |
| 分类管理 | `/categories` | 分类相关接口 |

---

## 🔍 通用规范

### 请求格式

- 所有请求和响应均为 `JSON` 格式
- 请求头需包含：`Content-Type: application/json`

### 响应格式

```json
{
  "code": 200,        // 状态码
  "message": "success", // 消息
  "data": {}          // 数据
}
```

### 分页参数

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| page | int | 页码 | 1 |
| page_size | int | 每页数量 | 20 |

### 分页响应

```json
{
  "data": [...],
  "pagination": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

### 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

---

## 📌 话题管理接口

### 1. 获取话题列表

**请求**

```http
GET /api/v1/topics?page=1&page_size=20&category=美妆护肤
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| page_size | int | 否 | 每页数量，默认 20 |
| category | string | 否 | 分类筛选 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "topic_name": "早C晚A护肤法",
      "topic_tag": "#早C晚A护肤法",
      "category": "美妆护肤",
      "created_at": "2026-02-11T10:00:00"
    }
  ],
  "pagination": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

### 2. 搜索话题

**请求**

```http
GET /api/v1/topics/search?keyword=护肤&page=1&page_size=20
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 是 | 搜索关键词 |
| category | string | 否 | 分类筛选 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页数量 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "topic_name": "早C晚A护肤法",
      "topic_tag": "#早C晚A护肤法",
      "category": "美妆护肤",
      "created_at": "2026-02-11T10:00:00"
    }
  ],
  "pagination": {
    "total": 10,
    "page": 1,
    "page_size": 20,
    "total_pages": 1
  }
}
```

---

### 3. 获取话题详情

**请求**

```http
GET /api/v1/topics/{topic_id}
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "topic_name": "早C晚A护肤法",
    "topic_tag": "#早C晚A护肤法",
    "category": "美妆护肤",
    "created_at": "2026-02-11T10:00:00",
    "trends": [
      {
        "id": 1,
        "topic_id": 1,
        "record_date": "2026-02-11",
        "heat_value": 2800000,
        "note_count": 156800,
        "crawl_time": "2026-02-11T10:00:00"
      }
    ]
  }
}
```

---

### 4. 获取话题趋势

**请求**

```http
GET /api/v1/topics/{topic_id}/trends?days=30
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| days | int | 否 | 天数，默认 30 |

**响应示例**

```json
[
  {
    "id": 1,
    "topic_id": 1,
    "record_date": "2026-02-11",
    "heat_value": 2800000,
    "note_count": 156800,
    "crawl_time": "2026-02-11T10:00:00"
  }
]
```

---

### 5. 删除话题

**请求**

```http
DELETE /api/v1/topics/{topic_id}
```

**响应示例**

```json
{
  "code": 200,
  "message": "删除成功"
}
```

---

## 🤖 爬虫任务接口

### 1. 爬取热门话题

**请求**

```http
POST /api/v1/crawler/hot-topics
Content-Type: application/json

{
  "category": "美妆护肤",
  "limit": 50
}
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category | string | 否 | 分类名称，为空则爬取所有 |
| limit | int | 否 | 数量限制，默认 50 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "crawl_1707632000",
    "topics_count": 50,
    "topics": [
      {
        "topic_name": "早C晚A护肤法",
        "topic_tag": "#早C晚A护肤法",
        "category": "美妆护肤",
        "heat_value": 2800000,
        "note_count": 156800
      }
    ]
  }
}
```

---

### 2. 爬取话题详情

**请求**

```http
POST /api/v1/crawler/topic-detail
Content-Type: application/json

{
  "topic_name": "早C晚A护肤法",
  "topic_tag": "#早C晚A护肤法"
}
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| topic_name | string | 是 | 话题名称 |
| topic_tag | string | 否 | 话题标签 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "topic_name": "早C晚A护肤法",
    "topic_tag": "#早C晚A护肤法",
    "detail": {
      "heat_value": 2800000,
      "note_count": 156800,
      "trend_direction": "up",
      "trend_percentage": 15.5
    }
  }
}
```

---

### 3. 爬取所有分类

**请求**

```http
POST /api/v1/crawler/all-categories
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "crawl_1707632000",
    "total_topics": 200,
    "saved_topics": 150
  }
}
```

---

### 4. 查询任务状态

**请求**

```http
GET /api/v1/crawler/tasks/{task_id}
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "crawl_1707632000",
    "status": "success",
    "start_time": "2026-02-11T10:00:00",
    "end_time": "2026-02-11T10:05:00",
    "topics_count": 50,
    "error_message": null
  }
}
```

---

## 📊 数据统计接口

### 1. 统计概览

**请求**

```http
GET /api/v1/stats/overview
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_topics": 1000,
    "total_categories": 8,
    "today_new_topics": 50,
    "hot_topics_count": 100
  }
}
```

---

### 2. 趋势统计

**请求**

```http
GET /api/v1/stats/trends?days=7
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| days | int | 否 | 天数，默认 7 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "avg_heat_value": 1500000.5,
    "max_heat_value": 5000000,
    "total_notes": 10000000,
    "days": 7
  }
}
```

---

### 3. 分类统计

**请求**

```http
GET /api/v1/stats/categories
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
        "topic_count": 300
      },
      {
        "name": "穿搭时尚",
        "topic_count": 250
      }
    ]
  }
}
```

---

### 4. 热门话题排行

**请求**

```http
GET /api/v1/stats/hot-topics?limit=10
```

**参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| limit | int | 否 | 数量限制，默认 10 |

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "topics": [
      {
        "id": 1,
        "topic_name": "早C晚A护肤法",
        "topic_tag": "#早C晚A护肤法",
        "category": "美妆护肤",
        "heat_value": 2800000,
        "note_count": 156800
      }
    ]
  }
}
```

---

### 5. 增长趋势

**请求**

```http
GET /api/v1/stats/growth?days=7
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "growth": [
      {
        "date": "2026-02-05",
        "new_topics": 10
      },
      {
        "date": "2026-02-06",
        "new_topics": 15
      }
    ]
  }
}
```

---

## 📁 分类管理接口

### 1. 获取所有分类

**请求**

```http
GET /api/v1/categories
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "美妆护肤",
      "display_order": 1,
      "topic_count": 300,
      "updated_at": "2026-02-11T10:00:00"
    }
  ]
}
```

---

### 2. 获取分类详情

**请求**

```http
GET /api/v1/categories/{category_id}
```

**响应示例**

```json
{
  "id": 1,
  "name": "美妆护肤",
  "display_order": 1,
  "topic_count": 300,
  "updated_at": "2026-02-11T10:00:00"
}
```

---

### 3. 获取分类下的话题

**请求**

```http
GET /api/v1/categories/{category_id}/topics?page=1&page_size=20
```

**响应示例**

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "topic_name": "早C晚A护肤法",
      "topic_tag": "#早C晚A护肤法",
      "category": "美妆护肤",
      "created_at": "2026-02-11T10:00:00"
    }
  ],
  "pagination": {
    "total": 300,
    "page": 1,
    "page_size": 20,
    "total_pages": 15
  }
}
```

---

## 💻 前端对接示例

### Vue 3 + Axios 示例

```javascript
// api.js
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  timeout: 30000,
})

// 获取话题列表
export const getTopics = (params) => {
  return api.get('/topics', { params })
}

// 搜索话题
export const searchTopics = (keyword, params) => {
  return api.get('/topics/search', { 
    params: { keyword, ...params } 
  })
}

// 爬取热门话题
export const crawlHotTopics = (data) => {
  return api.post('/crawler/hot-topics', data)
}

// 获取统计概览
export const getStatsOverview = () => {
  return api.get('/stats/overview')
}
```

### React + Fetch 示例

```javascript
// api.js
const BASE_URL = 'http://localhost:8000/api/v1'

// 获取话题列表
export async function getTopics(page = 1, pageSize = 20) {
  const response = await fetch(
    `${BASE_URL}/topics?page=${page}&page_size=${pageSize}`
  )
  return response.json()
}

// 搜索话题
export async function searchTopics(keyword) {
  const response = await fetch(
    `${BASE_URL}/topics/search?keyword=${encodeURIComponent(keyword)}`
  )
  return response.json()
}

// 爬取话题
export async function crawlTopics(category, limit = 50) {
  const response = await fetch(`${BASE_URL}/crawler/hot-topics`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ category, limit }),
  })
  return response.json()
}
```

### 页面使用示例

```vue
<template>
  <div>
    <h1>热门话题</h1>
    
    <!-- 搜索框 -->
    <input 
      v-model="keyword" 
      @input="handleSearch"
      placeholder="搜索话题..."
    />
    
    <!-- 话题列表 -->
    <div v-for="topic in topics" :key="topic.id">
      <h3>{{ topic.topic_name }}</h3>
      <p>{{ topic.topic_tag }}</p>
      <span>{{ topic.category }}</span>
    </div>
    
    <!-- 分页 -->
    <button @click="prevPage" :disabled="page === 1">上一页</button>
    <span>{{ page }} / {{ totalPages }}</span>
    <button @click="nextPage" :disabled="page === totalPages">下一页</button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getTopics, searchTopics } from './api'

const topics = ref([])
const keyword = ref('')
const page = ref(1)
const pageSize = ref(20)
const totalPages = ref(1)

// 获取话题列表
const fetchTopics = async () => {
  const res = await getTopics({
    page: page.value,
    page_size: pageSize.value
  })
  topics.value = res.data.data
  totalPages.value = res.data.pagination.total_pages
}

// 搜索话题
const handleSearch = async () => {
  if (!keyword.value) {
    fetchTopics()
    return
  }
  const res = await searchTopics(keyword.value)
  topics.value = res.data.data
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

onMounted(fetchTopics)
</script>
```

---

## 🔧 常见问题

### Q1: 跨域问题

如果前端访问出现 CORS 错误，后端已配置允许跨域：

```python
# 已配置在 main.py 中
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

生产环境应限制为具体域名：

```python
allow_origins=["https://your-frontend.com"]
```

### Q2: 接口返回 500 错误

- 检查后端服务是否正常运行
- 查看后端日志定位问题
- 检查数据库连接是否正常

### Q3: 爬虫任务卡住

- 爬取大量数据需要时间，请耐心等待
- 可以通过任务状态接口查询进度
- 每个分类之间有 1 秒延迟避免频率限制

---

## 📞 技术支持

如有问题，请查看：
- API 文档：`http://localhost:8000/docs`
- 后端日志：`backend/logs/crawler.log`

---

**文档版本**: 1.0.0  
**最后更新**: 2026-02-11
