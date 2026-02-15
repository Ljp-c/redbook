# 前后端API调用匹配对比报告

## 一、话题相关API匹配情况

| 前端API调用 | 后端API接口 | 匹配状态 | 说明 |
| --- | --- | --- | --- |
| `GET /api/v1/topics/hot` | `GET /api/v1/topics/hot` | ✅ 完全匹配 | 参数一致（search、category、time_range、page、page_size） |
| `GET /api/v1/topics/categories/list` | `GET /api/v1/topics/categories/list` | ✅ 完全匹配 | 无参数 |
| `GET /api/v1/topics/{topicId}` | `GET /api/v1/topics/{topic_id}` | ✅ 完全匹配 | 路径参数一致 |
| `GET /api/v1/topics/{topicId}/trends` | `GET /api/v1/topics/{topic_id}/trends` | ✅ 完全匹配 | 参数一致（days） |

## 二、认证相关API匹配情况

| 前端API调用 | 后端API接口 | 匹配状态 | 说明 |
| --- | --- | --- | --- |
| `POST /api/v1/auth/register` | `POST /api/v1/auth/register` | ✅ 完全匹配 | 请求体一致（username、email、password） |
| `POST /api/v1/auth/login` | `POST /api/v1/auth/login` | ✅ 完全匹配 | 请求体一致（username、password） |
| `GET /api/v1/auth/me` | `GET /api/v1/auth/me` | ✅ 完全匹配 | 无参数，返回用户信息一致 |

## 三、爬虫控制API匹配情况

| 前端API调用 | 后端API接口 | 匹配状态 | 说明 |
| --- | --- | --- | --- |
| `POST /api/v1/crawler/start` | `POST /api/v1/crawler/start` | ✅ 完全匹配 | 请求体一致（category） |
| `GET /api/v1/crawler/status/{taskId}` | `GET /api/v1/crawler/status/{task_id}` | ✅ 完全匹配 | 路径参数一致 |

## 四、数据导出API匹配情况

| 前端API调用 | 后端API接口 | 匹配状态 | 说明 |
| --- | --- | --- | --- |
| `GET /api/v1/export/topics` | `GET /api/v1/export/topics` | ✅ 完全匹配 | 参数一致（topic_ids、time_range） |

## 五、基础配置匹配情况

| 配置项 | 前端配置 | 后端配置 | 匹配状态 |
| --- | --- | --- | --- |
| 基础URL | `http://localhost:8000` | 运行在8000端口 | ✅ 匹配 |
| 认证方式 | Bearer Token | JWT Token | ✅ 匹配 |
| 响应格式 | JSON | JSON | ✅ 匹配 |

## 六、总结

✅ **所有API调用均完全匹配**

前后端API接口定义和调用方式完全一致，包括路径、参数、请求体和响应格式。前端使用Axios封装的API调用与后端FastAPI接口完美对接。

### 匹配率：100%

所有API接口均实现了正确的前后端对接，没有发现不匹配的情况。