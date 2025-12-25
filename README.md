# FinInsight - 金融资讯情报平台

私募股权（PE/VC）领域的资讯聚合与智能分析平台 MVP。

## 项目结构

```
FinInsight/
├── backend/          # FastAPI 后端
├── frontend/         # Next.js 前端
└── docker-compose.yml
```

## 快速开始

### 1. 启动基础设施

```bash
# 启动 PostgreSQL 和 MinIO
docker-compose up -d
```

### 2. 配置后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制 .env.example 并修改）
cp .env.example .env

# 初始化数据库（需要先安装 pgvector）
# 数据库迁移（使用 Alembic）
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# 安装 Playwright 浏览器
playwright install chromium

# 启动后端服务
uvicorn app.main:app --reload
```

### 3. 配置前端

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

### 4. 访问应用

- 前端: http://localhost:3000
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs
- MinIO 控制台: http://localhost:9001 (minioadmin/minioadmin)

## 功能特性

### 后端

- **数据接收 API**: `/api/ingest/extension` - 接收 WebCut 插件数据
- **文章 API**: `/api/articles` - 获取文章列表和详情
- **图表 API**: `/api/charts` - 搜索和获取图表
- **AI 处理管道**: 自动处理文章内容，生成总结和图表分析

### 前端

- **Dashboard**: 时间轴展示文章列表
- **文章详情页**: Split Screen 布局，左侧 AI 总结，右侧原始页面
- **图表墙**: 搜索和浏览图表

## 数据流程

1. WebCut 插件发送数据到 `/api/ingest/extension`
2. 后端保存 HTML、PDF、图片到 S3
3. 创建数据库记录
4. 触发后台 AI 处理任务：
   - HTML 清洗和文本提取
   - 文本分块和向量化
   - 图表分析（Vision API）
   - 生成总结（GPT-4）

## 环境变量

### 后端 (.env)

```env
DATABASE_URL=postgresql://fininsight:fininsight@localhost:5432/fininsight
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=fininsight
OPENAI_API_KEY=sk-...
```

### 前端 (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 技术栈

- **后端**: FastAPI, SQLAlchemy, PostgreSQL + pgvector, MinIO, OpenAI API
- **前端**: Next.js 14, React, Tailwind CSS, TypeScript
- **AI**: OpenAI GPT-4, Vision API, Embeddings API

## 注意事项

1. 首次运行需要安装 Playwright 浏览器: `playwright install chromium`
2. 确保 PostgreSQL 已安装 pgvector 扩展
3. OpenAI API Key 需要配置才能使用 AI 功能
4. MVP 阶段暂不实现用户认证，使用 `user_id` 字段区分数据

