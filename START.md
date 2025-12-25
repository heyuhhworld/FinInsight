# FinInsight 启动指南

## 当前状态

✅ 后端依赖已安装（部分）
✅ 数据库表结构已创建
⚠️ Docker 未检测到（需要安装 Docker Desktop）
⚠️ OpenAI API Key 需要配置

## 启动步骤

### 1. 安装 Docker（如果未安装）

访问 https://www.docker.com/products/docker-desktop/ 下载并安装 Docker Desktop for Mac

### 2. 启动基础设施

```bash
cd /Users/flora/Documents/CursorProject/FinInsight

# 使用新版本 Docker Compose（如果已安装 Docker）
docker compose up -d

# 或使用旧版本
docker-compose up -d
```

等待服务启动后验证：
```bash
docker compose ps
# 应该看到 postgres 和 minio 服务运行中
```

### 3. 配置 OpenAI API Key

编辑 `backend/.env` 文件：
```bash
cd backend
nano .env  # 或使用其他编辑器
```

将 `OPENAI_API_KEY=sk-your-api-key-here` 替换为你的实际 API Key

### 4. 安装后端依赖（如果未完成）

```bash
cd backend
pip3 install -r requirements.txt
playwright install chromium
```

### 5. 初始化数据库（如果表未创建）

```bash
cd backend

# 方式1: 使用 Python 直接创建（已完成）
python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"

# 方式2: 使用 Alembic（推荐）
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 6. 启动后端服务

```bash
cd backend

# 方式1: 使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 方式2: 使用 run.py
python3 run.py

# 方式3: 使用 Makefile
make dev
```

验证后端：访问 http://localhost:8000/docs

### 7. 安装前端依赖并启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

验证前端：访问 http://localhost:3000

## 快速验证

### 检查后端健康状态
```bash
curl http://localhost:8000/health
# 应该返回: {"status":"ok"}
```

### 检查 API 文档
访问 http://localhost:8000/docs

### 测试数据接收（使用 WebCut 插件）
1. 在 Chrome 中加载 WebCut 扩展
2. 配置 API Endpoint: `http://localhost:8000/api/ingest/extension`
3. 配置 User ID
4. 访问网页并点击"采集并保存"

## 常见问题

### Docker 未安装
- 安装 Docker Desktop for Mac
- 或使用本地 PostgreSQL 和 MinIO（需要手动配置）

### 数据库连接失败
- 检查 Docker 服务是否运行
- 检查 `.env` 文件中的 `DATABASE_URL`
- 确认 PostgreSQL 容器已启动

### OpenAI API 调用失败
- 检查 `.env` 文件中的 `OPENAI_API_KEY`
- 确认 API Key 有效且有余额
- 检查网络连接

### 前端无法连接后端
- 检查后端服务是否运行
- 检查 `frontend/.env.local` 中的 `NEXT_PUBLIC_API_URL`
- 检查 CORS 配置

## 当前运行状态

- ✅ 后端服务：已在后台启动（端口 8000）
- ⏳ 前端服务：已在后台启动（端口 3000）
- ⚠️ Docker：需要手动安装和启动
- ⚠️ OpenAI API Key：需要在 `.env` 文件中配置

## 下一步

1. 安装 Docker Desktop
2. 启动 Docker 服务
3. 运行 `docker compose up -d`
4. 配置 OpenAI API Key
5. 访问 http://localhost:3000 查看前端
6. 访问 http://localhost:8000/docs 查看 API 文档

