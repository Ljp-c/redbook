# 小红书爬虫系统

基于 Firecrawl 框架的企业级网页爬虫系统，用于爬取小红书探索页面内容并持久化到 PostgreSQL 数据库。

## 功能特性

- **企业级架构**：分层设计，职责清晰，模块化程度高
- **高性能**：数据库连接池、批量操作、频率限制
- **高可靠性**：完整的错误处理、重试机制、事务管理
- **可观测性**：结构化日志、详细的统计信息
- **安全性**：参数化查询防止SQL注入、SSL连接选项
- **易用性**：命令行界面、详细的文档和示例

## 技术栈

- **爬虫框架**: Firecrawl (firecrawl-py)
- **数据库**: PostgreSQL + psycopg2
- **数据验证**: Pydantic V2
- **日志**: Python logging + JSON结构化日志
- **配置**: python-dotenv

## 项目结构

```
xiaohongshu_crawler/
├── config/                 # 配置模块
│   ├── __init__.py
│   ├── database_config.py  # 数据库配置
│   ├── firecrawl_config.py # Firecrawl配置
│   └── settings.py         # 应用配置
├── core/                   # 核心模块
│   ├── __init__.py
│   ├── crawler.py          # 爬虫实现
│   ├── parser.py           # 内容解析器
│   └── scheduler.py        # 任务调度器
├── database/               # 数据库模块
│   ├── __init__.py
│   ├── connection.py       # 连接池管理
│   ├── models.py           # 数据模型
│   ├── repository.py       # 数据仓储
│   └── migrations/         # 数据库迁移
│       └── 001_create_tables.sql
├── services/               # 服务层
│   ├── __init__.py
│   ├── crawl_service.py    # 爬取服务
│   ├── data_service.py     # 数据服务
│   └── storage_service.py  # 存储服务
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── decorators.py       # 装饰器
│   ├── exceptions.py       # 异常类
│   ├── logger.py           # 日志工具
│   └── validators.py       # 验证器
├── tests/                  # 测试模块
│   ├── __init__.py
│   ├── test_crawler.py
│   ├── test_parser.py
│   └── test_repository.py
├── .env                    # 环境变量
├── .env.example            # 环境变量示例
├── docker-compose.yml      # Docker编排
├── main.py                 # 主入口
├── requirements.txt        # 依赖列表
└── README.md               # 项目文档
```

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd xiaohongshu_crawler

# 创建虚拟环境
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

.env 文件示例：

```env
# ================================================
# PostgreSQL 数据库配置
# ================================================
DB_HOST=localhost
DB_PORT=5432
DB_NAME=xiaohongshu_crawler
DB_USER=postgres
DB_PASSWORD=your_password
DB_MIN_CONNECTIONS=2
DB_MAX_CONNECTIONS=10

# ================================================
# Firecrawl 配置
# ================================================
FIRECRAWL_API_KEY=your_api_key_here
FIRECRAWL_API_URL=https://api.firecrawl.dev

# ================================================
# 爬虫配置
# ================================================
CRAWL_DELAY_SECONDS=2
CRAWL_MAX_RETRIES=3
CRAWL_TIMEOUT_SECONDS=30

# ================================================
# 日志配置
# ================================================
LOG_LEVEL=INFO
LOG_FILE_PATH=logs/crawler.log
LOG_MAX_SIZE_MB=10
LOG_BACKUP_COUNT=5

# ================================================
# 运行环境
# ================================================
ENVIRONMENT=development
```

### 3. 启动数据库

```bash
# 使用 Docker 启动 PostgreSQL
docker-compose up -d postgres

# 等待数据库启动完成
docker-compose logs -f postgres
```

### 4. 执行数据库迁移

```bash
python main.py migrate
```

### 5. 运行爬虫

```bash
# 爬取指定 URL
python main.py crawl --url "https://www.xiaohongshu.com/explore"

# 查看爬取统计
python main.py stats
```

## 使用示例

### 基本使用

```python
from xiaohongshu_crawler.services.crawl_service import CrawlService

# 使用上下文管理器
with CrawlService() as service:
    # 执行爬取
    result = service.crawl_url("https://www.xiaohongshu.com/explore")
    
    print(f"任务ID: {result['task_id']}")
    print(f"爬取成功: {result['success']}")
    print(f"笔记数量: {result['notes_count']}")
    print(f"执行耗时: {result['duration_seconds']}s")
```

### 批量爬取

```python
from xiaohongshu_crawler.services.crawl_service import CrawlService

urls = [
    "https://www.xiaohongshu.com/explore",
    "https://www.xiaohongshu.com/explore?tab=food",
    "https://www.xiaohongshu.com/explore?tab=fashion",
]

with CrawlService() as service:
    results = service.crawl_multiple_urls(urls, delay_seconds=2)
    
    for result in results:
        print(f"URL: {result['task_id']}, 成功: {result['success']}")
```

### 使用装饰器

```python
from xiaohongshu_crawler.utils.decorators import retry, timer, rate_limit

# 自动重试（支持指数退避）
@retry(max_attempts=3, delay_seconds=1, backoff_factor=2)
def fetch_data():
    # 可能失败的网络请求
    pass

# 执行计时
@timer
def slow_operation():
    # 耗时操作
    pass

# 频率限制
@rate_limit(max_calls=5, period=60)
def api_call():
    # API 调用
    pass
```

### 自定义日志

```python
from xiaohongshu_crawler.utils.logger import get_logger, setup_logging

# 配置日志
setup_logging(
    log_level="DEBUG",
    log_file="logs/app.log",
    enable_json=True,  # 使用 JSON 格式
    enable_rotation=True  # 启用日志轮转
)

# 获取 logger
logger = get_logger(__name__)

# 记录日志
logger.info("Application started")
logger.error("An error occurred", exc_info=True)
```

## API 文档

### CrawlService

爬取服务类，负责业务逻辑编排。

#### 方法

- `crawl_url(url: str, task_type: str = "single") -> Dict[str, Any]`
  - 爬取单个 URL
  - task_type: "single" | "crawl" | "map"

- `crawl_multiple_urls(urls: List[str], delay_seconds: int = 2) -> List[Dict[str, Any]]`
  - 批量爬取多个 URL

- `get_task_status(task_id: UUID) -> Optional[Dict[str, Any]]`
  - 获取任务状态

- `get_crawl_statistics() -> Dict[str, Any]`
  - 获取爬取统计信息

### FirecrawlCrawler

爬虫类，封装 Firecrawl API。

#### 方法

- `scrape_url(url: str, **options) -> Optional[Dict[str, Any]]`
  - 单页面爬取

- `crawl_url(url: str, **options) -> Optional[Dict[str, Any]]`
  - 多页面爬取

- `map_url(url: str, **options) -> Optional[Dict[str, Any]]`
  - 获取站点地图

### ContentParser

内容解析器类。

#### 方法

- `parse_markdown_content(markdown: str, source_url: str) -> List[XiaohongshuNote]`
  - 解析 Markdown 内容

- `parse_html_content(html: str, source_url: str) -> List[XiaohongshuNote]`
  - 解析 HTML 内容

## 配置说明

### 数据库配置

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DB_HOST | 数据库主机 | localhost |
| DB_PORT | 数据库端口 | 5432 |
| DB_NAME | 数据库名称 | xiaohongshu_crawler |
| DB_USER | 数据库用户 | postgres |
| DB_PASSWORD | 数据库密码 | - |
| DB_MIN_CONNECTIONS | 最小连接数 | 2 |
| DB_MAX_CONNECTIONS | 最大连接数 | 10 |

### 爬虫配置

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| CRAWL_DELAY_SECONDS | 请求间隔(秒) | 2 |
| CRAWL_MAX_RETRIES | 最大重试次数 | 3 |
| CRAWL_TIMEOUT_SECONDS | 请求超时(秒) | 30 |

### 日志配置

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| LOG_LEVEL | 日志级别 | INFO |
| LOG_FILE_PATH | 日志文件路径 | logs/crawler.log |
| LOG_MAX_SIZE_MB | 单个日志文件大小(MB) | 10 |
| LOG_BACKUP_COUNT | 日志备份数量 | 5 |

## 注意事项

### 反爬虫策略

- 小红书有严格的反爬机制，需要合理设置请求间隔
- 考虑使用代理IP池
- 添加随机 User-Agent
- 必要时处理验证码

### 合规性

- 遵守 robots.txt 协议
- 遵守网站服务条款
- 控制爬取频率，不对服务器造成压力
- 仅用于学习研究目的

### 错误处理

- 所有外部调用都有 try-except 包装
- 实现优雅降级策略
- 记录详细错误日志便于排查

### 性能优化

- 使用数据库连接池
- 批量插入代替单条插入
- 考虑使用异步IO提升并发

### 安全性

- 敏感配置使用环境变量
- 数据库密码不要硬编码
- API Key 不要提交到版本控制

## 开发指南

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_crawler.py

# 生成覆盖率报告
pytest --cov=xiaohongshu_crawler --cov-report=html
```

### 代码格式化

```bash
# 使用 black 格式化代码
black xiaohongshu_crawler/

# 使用 isort 排序导入
isort xiaohongshu_crawler/
```

### 类型检查

```bash
# 使用 mypy 进行类型检查
mypy xiaohongshu_crawler/
```

## 许可证

MIT License

## 作者

Assistant

## 更新日志

### 2026-02-11

- 初始版本发布
- 实现完整的爬虫系统架构
- 支持 Firecrawl API 集成
- 支持 PostgreSQL 数据持久化
- 实现命令行界面
