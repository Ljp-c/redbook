# 项目重构操作说明文档

## 一、重构概述

本次重构旨在将小红书热门话题分析平台从原有的多目录分散结构，整合为符合企业级应用标准的模块化架构。

### 重构目标

1. 建立清晰的模块化目录结构
2. 实现代码分层架构（业务逻辑、数据访问、接口分离）
3. 移除重复依赖和冗余代码
4. 统一代码风格与命名规范
5. 优化构建流程

---

## 二、重构前后架构对比

### 重构前结构

```
redbook/
├── wormcatch/
│   ├── backend/
│   │   ├── app/               # 主应用代码
│   │   │   ├── api/           # API 路由
│   │   │   ├── crawler/       # 爬虫模块
│   │   │   ├── database/      # 数据库模块
│   │   │   ├── models/        # 数据模型
│   │   │   ├── scheduler/     # 调度器
│   │   │   ├── utils/         # 工具函数
│   │   │   ├── cache/         # 缓存
│   │   │   └── core/          # 核心配置
│   │   ├── tests/             # 测试代码
│   │   └── requirements.txt
│   └── xiaohongshu_crawler/   # 另一个爬虫模块（重复）
├── frontport/
│   └── backend/
│       └── app/                # 前端 API 服务
└── xiaohongshu-topic-dashboard-ui/  # 前端界面
```

### 重构后结构

```
redbook/
├── src/                       # 源代码主目录
│   ├── api/                   # API 路由层
│   ├── crawler/               # 爬虫模块
│   ├── database/              # 数据库访问层
│   ├── services/              # 业务服务层
│   ├── models/                # 数据模型
│   ├── schemas/               # Pydantic schemas
│   ├── core/                  # 核心配置
│   ├── scheduler/             # 调度器
│   ├── utils/                 # 工具函数
│   └── main.py                # 应用入口
├── test/                      # 测试代码
├── docs/                      # 文档
├── config/                    # 配置文件
├── scripts/                   # 脚本文件
├── pyproject.toml             # 项目配置
├── Makefile                   # 构建脚本
├── Dockerfile                 # Docker 配置
└── docker-compose.yml         # 容器编排
```

---

## 三、关键变更点

### 3.1 目录结构变更

| 原路径 | 新路径 | 说明 |
|--------|--------|------|
| `wormcatch/backend/app/` | `src/` | 源代码根目录 |
| `wormcatch/backend/app/api/` | `src/api/` | API 路由 |
| `wormcatch/backend/app/crawler/` | `src/crawler/` | 爬虫模块 |
| `wormcatch/backend/app/database/` | `src/database/` | 数据库层 |
| `wormcatch/backend/app/models/` | `src/models/` | 数据模型 |
| `wormcatch/backend/app/scheduler/` | `src/scheduler/` | 调度器 |
| `wormcatch/backend/app/utils/` | `src/utils/` | 工具函数 |
| `wormcatch/backend/tests/` | `test/` | 测试代码 |
| `wormcatch/backend/requirements.txt` | `requirements.txt` | 依赖文件 |

### 3.2 依赖变更

- **新增**: `pyproject.toml` - 统一的项目配置
- **保留**: `requirements.txt` - 向后兼容
- **移除**: 重复的爬虫依赖配置

### 3.3 入口文件变更

- **原入口**: `wormcatch/backend/main.py`
- **新入口**: `src/main.py`

---

## 四、新架构使用指南

### 4.1 环境配置

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 修改 `.env` 中的配置项：
- `DATABASE_URL`: 数据库连接串
- `REDIS_URL`: Redis 连接串
- `SECRET_KEY`: 应用密钥

### 4.2 安装依赖

```bash
# 安装生产依赖
make install

# 安装开发依赖
make dev
```

### 4.3 运行应用

```bash
# 本地运行
make run

# Docker 运行
make docker-up
```

### 4.4 测试

```bash
# 运行测试
make test

# 生成覆盖率报告
make test-coverage
```

---

## 五、代码规范说明

### 5.1 命名规范

- **模块名**: 小写下划线分隔 (`snake_case`)
- **类名**: 大驼峰命名 (`PascalCase`)
- **函数名**: 小写下划线分隔 (`snake_case`)
- **常量**: 全大写下划线分隔 (`UPPER_SNAKE_CASE`)

### 5.2 目录规范

```
src/
├── api/          # API 路由定义
├── services/     # 业务逻辑
├── models/       # 数据模型
├── schemas/      # Pydantic 模型
├── database/     # 数据库操作
├── crawler/      # 爬虫逻辑
├── scheduler/    # 任务调度
├── core/         # 核心配置
└── utils/        # 工具函数
```

### 5.3 导入规范

```python
# 标准库
import os
import sys
from typing import Optional

# 第三方库
from fastapi import APIRouter
from sqlalchemy import Column

# 本地模块
from src.models import User
from src.schemas import UserCreate
from src.services import UserService
```

---

## 六、后续优化建议

### 6.1 短期优化

1. **依赖路径修复**: 当前 src 目录下的代码仍使用 `from app.xxx` 导入，需批量替换为 `from src.xxx`
2. **类型注解完善**: 为关键函数添加返回类型注解
3. **测试覆盖**: 增加单元测试覆盖率

### 6.2 中期优化

1. **缓存优化**: 引入 Redis 缓存层
2. **监控告警**: 集成健康检查和指标监控
3. **CI/CD**: 配置自动化构建和部署流程

### 6.3 长期优化

1. **微服务拆分**: 将爬虫、API 服务分离
2. **多数据源**: 支持更多社交平台
3. **数据可视化**: 丰富前端展示

---

## 七、常见问题

### Q1: 如何运行爬虫?

```bash
python -m src.crawler.xhs_crawler
```

### Q2: 如何添加新的 API 路由?

在 `src/api/` 目录下创建新的路由文件，并在 `src/api/__init__.py` 中注册。

### Q3: 如何修改数据库模型?

1. 修改 `src/models/` 下的模型文件
2. 运行数据库迁移: `alembic upgrade head`

---

*文档版本: 1.0.0*
*更新日期: 2026-02-23*
