#!/bin/bash
set -e

# 打印欢迎信息
echo "========================================"
echo "小红书爬虫服务启动脚本"
echo "版本: 1.0.0"
echo "========================================"

# 检查环境变量
if [ -z "$DATABASE_URL" ]; then
    echo "警告: DATABASE_URL 环境变量未设置"
fi

if [ -z "$REDIS_URL" ]; then
    echo "警告: REDIS_URL 环境变量未设置"
fi

if [ -z "$SECRET_KEY" ]; then
    echo "警告: SECRET_KEY 环境变量未设置"
fi

# 等待数据库启动
if [ -n "$DATABASE_URL" ]; then
    echo "等待数据库启动..."
    
    # 解析数据库连接信息
    DB_HOST=$(echo $DATABASE_URL | awk -F'[@:/]' '{print $4}')
    DB_PORT=$(echo $DATABASE_URL | awk -F'[@:/]' '{print $5}')
    
    # 等待数据库端口开放
    while ! nc -z $DB_HOST $DB_PORT; do
        sleep 1
        echo "等待数据库..."
    done
    
    echo "数据库已启动"
fi

# 等待 Redis 启动
if [ -n "$REDIS_URL" ]; then
    echo "等待 Redis 启动..."
    
    # 解析 Redis 连接信息
    REDIS_HOST=$(echo $REDIS_URL | awk -F'[@:/]' '{print $4}')
    REDIS_PORT=$(echo $REDIS_URL | awk -F'[@:/]' '{print $5}')
    
    # 等待 Redis 端口开放
    while ! nc -z $REDIS_HOST $REDIS_PORT; do
        sleep 1
        echo "等待 Redis..."
    done
    
    echo "Redis 已启动"
fi

# 运行数据库迁移
echo "运行数据库迁移..."
python -m app.database.migrations

# 初始化数据库
echo "初始化数据库..."
python -m app.database.init

# 启动应用
echo "启动应用..."

# 根据环境变量选择启动命令
if [ "$DEBUG" = "true" ]; then
    echo "启动开发服务器..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    echo "启动生产服务器..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000
fi