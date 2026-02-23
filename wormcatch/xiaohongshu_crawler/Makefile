.PHONY: help install test lint format migrate crawl stats clean docker-up docker-down

help:
	@echo "小红书爬虫系统 - 可用命令:"
	@echo "  make install      - 安装依赖"
	@echo "  make test         - 运行测试"
	@echo "  make lint         - 代码检查"
	@echo "  make format       - 代码格式化"
	@echo "  make migrate      - 执行数据库迁移"
	@echo "  make crawl        - 运行爬虫"
	@echo "  make stats        - 显示统计信息"
	@echo "  make docker-up    - 启动 Docker 服务"
	@echo "  make docker-down  - 停止 Docker 服务"
	@echo "  make clean        - 清理临时文件"

install:
	pip install -r requirements.txt

test:
	pytest tests/ -v --cov=xiaohongshu_crawler --cov-report=term-missing

lint:
	mypy xiaohongshu_crawler/
	flake8 xiaohongshu_crawler/

format:
	black xiaohongshu_crawler/
	isort xiaohongshu_crawler/

migrate:
	python main.py migrate

crawl:
	python main.py crawl --url "https://www.xiaohongshu.com/explore"

stats:
	python main.py stats

docker-up:
	docker-compose up -d postgres

docker-down:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
