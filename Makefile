.PHONY: help install dev test lint format clean docker-build docker-up docker-down run

help:
	@echo "小红书热门话题分析平台 - 构建脚本"
	@echo ""
	@echo "可用命令:"
	@echo "  make install        - 安装生产依赖"
	@echo "  make dev            - 安装开发依赖"
	@echo "  make test           - 运行测试"
	@echo "  make lint           - 运行代码检查"
	@echo "  make format         - 自动格式化代码"
	@echo "  make clean          - 清理缓存文件"
	@echo "  make docker-build   - 构建 Docker 镜像"
	@echo "  make docker-up      - 启动 Docker 容器"
	@echo "  make docker-down    - 停止 Docker 容器"
	@echo "  make run            - 启动应用"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

test-coverage:
	pytest tests/ --cov=src --cov-report=xml --cov-report=term-missing

lint:
	ruff check src/ tests/
	mypy src/

format:
	black src/ tests/
	isort src/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	rm -rf htmlcov/ .coverage coverage.xml 2>/dev/null || true

docker-build:
	docker build -t redbook-crawler:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

run:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

dev-run:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug
