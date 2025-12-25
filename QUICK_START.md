# FinInsight 快速启动指南

## 📋 当前状态

✅ **后端服务**: 运行中 (http://localhost:8000)  
✅ **前端服务**: 运行中 (http://localhost:3000)  
✅ **错误处理**: 已修复，显示友好错误提示  
⚠️ **数据库服务**: 需要安装 Docker 并启动  

## 🚀 快速启动步骤

### 第 1 步: 安装 Docker Desktop

1. 访问：https://www.docker.com/products/docker-desktop/
2. 下载 "Docker Desktop for Mac"
3. 根据您的 Mac 芯片选择：
   - **Intel 芯片**: 下载 Intel 版本
   - **Apple Silicon (M1/M2/M3)**: 下载 Apple Silicon 版本
4. 安装并启动 Docker Desktop
5. 等待 Docker 图标在菜单栏显示为运行状态

### 第 2 步: 启动数据库服务

```bash
cd /Users/flora/Documents/CursorProject/FinInsight

# 启动服务（使用脚本）
./start_services.sh

# 或手动启动
docker compose up -d
```

### 第 3 步: 初始化数据库表

```bash
cd backend
python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
```

### 第 4 步: 验证服务

```bash
# 检查 Docker 服务
docker compose ps

# 测试 API
curl http://localhost:8000/health
# 应该返回: {"status":"ok"}

# 测试数据接收（应该不再返回 503 错误）
curl -X POST http://localhost:8000/api/ingest/extension \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test",
    "source_url": "https://example.com",
    "domain": "example.com",
    "title": "Test",
    "html_snapshot": "<html>test</html>",
    "captured_at": "2025-12-25T12:00:00Z"
  }'
```

### 第 5 步: 配置 Chrome 插件

1. 打开 Chrome 插件弹窗
2. 配置 API Endpoint: `http://localhost:8000/api/ingest/extension`
3. 配置 User ID（任意字符串，用于标识用户）
4. 点击"保存配置"
5. 点击"检查连接"，应该显示"已连接"

### 第 6 步: 测试数据采集

1. 打开要采集的网页（例如：https://www.perenews.com）
2. 点击 Chrome 插件的"采集并保存"按钮
3. 等待采集完成
4. 访问 http://localhost:3000 查看采集的文章

## 📊 服务地址

- **前端界面**: http://localhost:3000
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **MinIO 控制台**: http://localhost:9001
  - 用户名: `minioadmin`
  - 密码: `minioadmin`

## 🔧 常用命令

```bash
# 启动所有服务
docker compose up -d

# 停止所有服务
docker compose down

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f

# 重启服务
docker compose restart

# 查看后端日志
tail -f /tmp/fininsight_backend.log
```

## ❓ 常见问题

### Q: Docker 安装后无法启动
A: 
1. 确保 Mac 系统版本满足要求（macOS 10.15 或更高）
2. 检查系统偏好设置 > 安全性与隐私，允许 Docker 运行
3. 重启 Mac 后重试

### Q: 端口被占用
A:
```bash
# 检查端口占用
lsof -i :5432  # PostgreSQL
lsof -i :9000  # MinIO

# 如果被占用，可以修改 docker-compose.yml 中的端口映射
```

### Q: 数据库连接失败
A:
1. 确保 Docker 服务正在运行：`docker compose ps`
2. 检查数据库日志：`docker compose logs postgres`
3. 等待数据库完全启动（通常需要 10-30 秒）

### Q: 插件显示连接失败
A:
1. 检查后端服务是否运行：`curl http://localhost:8000/health`
2. 确认 API Endpoint 配置正确
3. 检查浏览器控制台是否有错误信息

## 📝 下一步

数据库服务启动后，您可以：
1. ✅ 使用 Chrome 插件采集网页数据
2. ✅ 在前端界面查看采集的文章
3. ✅ 使用 AI 分析功能（需要配置 OpenAI API Key）
4. ✅ 查看和搜索图表

详细配置请参考：
- `DATABASE_SETUP.md` - 数据库安装和配置
- `SETUP.md` - 完整设置指南
- `README.md` - 项目说明
