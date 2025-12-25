# FinInsight 平台设置指南

## 前置要求

- Python 3.9+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+ (通过 Docker)
- OpenAI API Key

## 快速开始

### 1. 启动基础设施

```bash
cd /Users/flora/Documents/CursorProject/FinInsight
docker-compose up -d
```

等待服务启动后，验证：
- PostgreSQL: `docker exec fininsight_postgres psql -U fininsight -d fininsight -c "SELECT 1;"`
- MinIO: 访问 http://localhost:9001 (minioadmin/minioadmin)

### 2. 配置后端

```bash
cd backend

# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 OPENAI_API_KEY
```

### 3. 初始化数据库

```bash
# 确保数据库已启动
docker-compose ps

# 运行数据库迁移
alembic upgrade head

# 或者手动创建表（如果迁移有问题）
# python -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
```

### 4. 启动后端服务

```bash
# 方式1: 使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 方式2: 使用 run.py
python run.py

# 方式3: 使用 Makefile
make dev
```

验证后端：访问 http://localhost:8000/docs

### 5. 配置前端

```bash
cd frontend

# 安装依赖
npm install

# 配置环境变量（可选）
# 创建 .env.local 文件：
# NEXT_PUBLIC_API_URL=http://localhost:8000

# 启动开发服务器
npm run dev
```

验证前端：访问 http://localhost:3000

## 测试数据接收

使用 WebCut 插件或直接调用 API：

```bash
curl -X POST http://localhost:8000/api/ingest/extension \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "source_url": "https://example.com",
    "domain": "example.com",
    "title": "测试文章",
    "html_snapshot": "<html><body><h1>测试</h1></body></html>",
    "captured_at": "2024-01-01T00:00:00Z",
    "extracted_images": []
  }'
```

## 常见问题

### 1. pgvector 扩展未安装

如果遇到 pgvector 相关错误：

```bash
# 进入 PostgreSQL 容器
docker exec -it fininsight_postgres psql -U fininsight -d fininsight

# 在 psql 中执行
CREATE EXTENSION IF NOT EXISTS vector;
```

### 2. MinIO 存储桶不存在

存储服务会自动创建存储桶，如果失败：

```bash
# 访问 MinIO 控制台 http://localhost:9001
# 手动创建名为 "fininsight" 的存储桶
```

### 3. OpenAI API 调用失败

- 检查 API Key 是否正确
- 检查账户余额
- 检查网络连接

### 4. Playwright 浏览器未安装

```bash
playwright install chromium
```

## 开发工具

### 数据库迁移

```bash
# 创建新迁移
alembic revision --autogenerate -m "描述"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

### 查看日志

```bash
# 后端日志
tail -f logs/app.log  # 如果配置了日志文件

# Docker 日志
docker-compose logs -f postgres
docker-compose logs -f minio
```

## 生产环境部署

1. 修改 `.env` 文件，使用生产环境配置
2. 设置 `DEBUG=false`
3. 配置 HTTPS
4. 使用生产级数据库和存储
5. 配置反向代理（Nginx）
6. 设置监控和日志

