# 小红书热门话题分析平台 - 数据采集模块

基于 FastAPI + Firecrawl 的小红书热门话题爬虫系统。

## 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── config.py              # 配置管理
│   ├── database.py            # 数据库连接
│   ├── core/
│   │   ├── __init__.py
│   │   └── exceptions.py      # 自定义异常
│   ├── crawler/
│   │   ├── __init__.py
│   │   ├── firecrawl_client.py # Firecrawl 客户端
│   │   ├── xhs_crawler.py      # 小红书爬虫
│   │   └── data_parser.py      # 数据解析器
│   ├── models/
│   │   ├── __init__.py
│   │   ├── topic.py            # Topic 模型
│   │   ├── category.py         # Category 模型
│   │   └── crawl_log.py        # CrawlLog 模型
│   └── utils/
│       ├── __init__.py
│       └── helpers.py          # 辅助函数
├── .env.example               # 环境变量示例
├── requirements.txt           # 依赖列表
└── run_crawler.py            # 运行脚本
```

## 快速开始

### 1. 安装依赖

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入实际配置
```

**必须配置的项：**
- `FIRECRAWL_API_KEY` - 从 [Firecrawl](https://firecrawl.dev) 获取
- `DB_PASSWORD` - PostgreSQL 数据库密码

### 3. 启动 PostgreSQL 数据库

**使用 Docker（推荐）：**

```bash
# 创建 docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: xhs_postgres
    environment:
      POSTGRES_DB: xhs_topics
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: your_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
EOF

# 启动数据库
docker-compose up -d

# 检查状态
docker-compose ps
```

**或手动安装 PostgreSQL：**

```bash
# Windows: 下载安装包 https://www.postgresql.org/download/windows/
# Mac: brew install postgresql
# Linux: sudo apt-get install postgresql
```

### 4. 运行爬虫

```bash
# 直接运行示例脚本
python run_crawler.py
```

## 使用示例

### 基础使用

```python
import asyncio
from app.crawler import FirecrawlClient, XHSCrawler
from app.config import get_settings

async def main():
    # 获取配置
    settings = get_settings()
    
    # 创建客户端
    client = FirecrawlClient(api_key=settings.FIRECRAWL_API_KEY)
    crawler = XHSCrawler(client)
    
    # 爬取热门话题
    topics = await crawler.crawl_hot_topics()
    print(f"获取 {len(topics)} 个话题")
    
    # 爬取指定分类
    beauty_topics = await crawler.crawl_category_topics("美妆护肤")
    
    # 爬取所有分类
    all_topics = await crawler.crawl_all_categories()

# 运行
asyncio.run(main())
```

### 爬取话题详情

```python
# 获取话题详情
detail = await crawler.crawl_topic_detail("早C晚A", "#早C晚A")
print(f"热度: {detail['heat_value']}")
print(f"笔记数: {detail['note_count']}")
```

### 批量爬取

```python
# 批量爬取话题列表
topic_list = [
    {"topic_name": "早C晚A", "topic_tag": "#早C晚A"},
    {"topic_name": "OOTD", "topic_tag": "#OOTD"},
]

results = await crawler.batch_crawl_topics(topic_list)
```

## 数据库操作

### 创建表

```python
import asyncio
from app.database import init_db, create_tables

async def setup():
    await init_db()
    await create_tables()

asyncio.run(setup())
```

### 使用 SQLAlchemy 操作数据

```python
from sqlalchemy import select
from app.database import get_session
from app.models import Topic, TopicTrend

async def save_topic(topic_data):
    async for session in get_session():
        # 创建话题
        topic = Topic(
            topic_name=topic_data["topic_name"],
            topic_tag=topic_data.get("topic_tag"),
            category=topic_data.get("category", "其他"),
        )
        session.add(topic)
        await session.commit()
        
        # 创建趋势数据
        trend = TopicTrend(
            topic_id=topic.id,
            record_date=date.today(),
            heat_value=topic_data["heat_value"],
            note_count=topic_data["note_count"],
        )
        session.add(trend)
        await session.commit()
```

## API 参考

### XHSCrawler 方法

| 方法 | 描述 | 参数 |
|------|------|------|
| `crawl_hot_topics()` | 爬取热门话题 | - |
| `crawl_category_topics(category)` | 爬取指定分类 | category: 分类名称 |
| `crawl_all_categories()` | 爬取所有分类 | - |
| `crawl_topic_detail(name, tag)` | 爬取话题详情 | name: 话题名, tag: 标签 |
| `batch_crawl_topics(list)` | 批量爬取 | list: 话题列表 |

### TopicDataParser 方法

| 方法 | 描述 | 示例 |
|------|------|------|
| `parse_heat_value(text)` | 解析热度值 | "2.8万" → 28000 |
| `parse_note_count(text)` | 解析笔记数 | "1.5亿" → 150000000 |
| `clean_topic_name(name)` | 清理话题名 | - |
| `extract_topic_tag(text)` | 提取话题标签 | - |
| `extract_category(html)` | 提取分类 | - |

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DB_HOST` | 数据库主机 | localhost |
| `DB_PORT` | 数据库端口 | 5432 |
| `DB_NAME` | 数据库名 | xhs_topics |
| `DB_USER` | 数据库用户 | postgres |
| `DB_PASSWORD` | 数据库密码 | - |
| `FIRECRAWL_API_KEY` | Firecrawl API Key | - |
| `LOG_LEVEL` | 日志级别 | INFO |
| `ENVIRONMENT` | 运行环境 | development |

## 常见问题

### 1. ImportError: No module named 'app'

确保在 `backend` 目录下运行脚本，或者正确设置 Python 路径：

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

### 2. 数据库连接失败

检查：
- PostgreSQL 是否已启动
- `.env` 中的数据库配置是否正确
- 数据库是否存在

### 3. Firecrawl API 错误

- 检查 `FIRECRAWL_API_KEY` 是否设置正确
- 检查 API Key 是否有效
- 检查网络连接

### 4. 爬虫返回空数据

- 小红书页面结构可能变化，需要更新解析器
- 检查是否被反爬虫机制拦截
- 增加请求间隔时间

## 开发指南

### 代码格式化

```bash
# 使用 black 格式化代码
black app/

# 使用 isort 排序导入
isort app/
```

### 运行测试

```bash
pytest tests/ -v
```

### 类型检查

```bash
mypy app/
```

## 注意事项

1. **API 限制**: Firecrawl 有调用频率限制，请合理设置请求间隔
2. **反爬虫**: 小红书有反爬虫机制，建议：
   - 设置合理的请求间隔（2-5秒）
   - 使用代理池（生产环境）
   - 控制爬取频率
3. **数据存储**: 大量数据建议分批存储，避免内存溢出
4. **合规性**: 遵守小红书 robots.txt 和服务条款

## 许可证

MIT License
