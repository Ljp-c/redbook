# 脚本目录

此目录用于存放项目脚本文件。

## 用途

- 构建脚本
- 部署脚本
- 数据库迁移脚本
- 定时任务脚本
- 开发工具脚本

## 常用脚本

| 脚本名 | 说明 |
|--------|------|
| init_db.py | 数据库初始化 |
| migrate.py | 数据库迁移 |
| deploy.sh | 部署脚本 |
| backup.sh | 备份脚本 |

## 使用方式

```bash
# 初始化数据库
python scripts/init_db.py

# 执行部署
bash scripts/deploy.sh
```
