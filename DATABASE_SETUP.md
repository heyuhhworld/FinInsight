# 数据库服务安装和启动指南

## 当前状态
✅ **错误处理已修复**：插件现在显示清晰的错误提示  
⚠️ **需要安装 Docker**：系统未检测到 Docker  

## 选项 1: 安装 Docker Desktop（推荐）

### macOS 安装步骤

1. **下载 Docker Desktop**
   - 访问：https://www.docker.com/products/docker-desktop/
   - 下载 "Docker Desktop for Mac"
   - 根据您的 Mac 芯片选择（Intel 或 Apple Silicon/M1/M2/M3）

2. **安装 Docker Desktop**
   - 双击下载的 `.dmg` 文件
   - 将 Docker 图标拖拽到 Applications 文件夹
   - 打开 Applications 文件夹，双击 Docker 图标启动
   - 按照提示完成安装和初始化

3. **验证安装**
   ```bash
   docker --version
   docker compose version
   ```

4. **启动数据库服务**
   ```bash
   cd /Users/flora/Documents/CursorProject/FinInsight
   docker compose up -d
   ```

5. **检查服务状态**
   ```bash
   docker compose ps
   # 应该看到 postgres 和 minio 服务都在运行
   ```

6. **初始化数据库表**
   ```bash
   cd backend
   python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
   ```

## 选项 2: 使用本地 PostgreSQL（高级用户）

如果您已经安装了 PostgreSQL，可以修改配置使用本地数据库：

### 1. 检查本地 PostgreSQL
```bash
which psql
psql --version
```

### 2. 创建数据库
```bash
# 连接到 PostgreSQL
psql -U postgres

# 在 PostgreSQL 命令行中执行：
CREATE DATABASE fininsight;
CREATE USER fininsight WITH PASSWORD 'fininsight';
GRANT ALL PRIVILEGES ON DATABASE fininsight TO fininsight;
\c fininsight
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

### 3. 修改后端配置

编辑 `backend/.env` 文件：
```bash
DATABASE_URL=postgresql://fininsight:fininsight@localhost:5432/fininsight
```

### 4. 初始化数据库表
```bash
cd backend
python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
```

## 快速启动脚本

创建 `start_services.sh` 文件：

```bash
#!/bin/bash
# 启动 FinInsight 服务

echo "🚀 启动 FinInsight 服务..."

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker Desktop"
    echo "   下载地址: https://www.docker.com/products/docker-desktop/"
    exit 1
fi

# 启动 Docker 服务
echo "📦 启动 Docker 服务..."
cd /Users/flora/Documents/CursorProject/FinInsight
docker compose up -d

# 等待数据库启动
echo "⏳ 等待数据库启动..."
sleep 5

# 检查服务状态
if docker compose ps | grep -q "Up"; then
    echo "✅ Docker 服务已启动"
else
    echo "❌ Docker 服务启动失败"
    exit 1
fi

# 初始化数据库表
echo "🗄️  初始化数据库表..."
cd backend
python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"

if [ $? -eq 0 ]; then
    echo "✅ 数据库表初始化成功"
else
    echo "❌ 数据库表初始化失败"
    exit 1
fi

echo ""
echo "🎉 所有服务已启动！"
echo ""
echo "📊 服务状态:"
echo "  - 后端 API: http://localhost:8000"
echo "  - 前端界面: http://localhost:3000"
echo "  - MinIO 控制台: http://localhost:9001 (用户名: minioadmin, 密码: minioadmin)"
echo ""
echo "✅ 现在可以在 Chrome 插件中使用数据采集功能了！"
```

使用脚本：
```bash
chmod +x start_services.sh
./start_services.sh
```

## 验证数据库连接

启动数据库后，测试连接：

```bash
# 测试 API
curl -X POST http://localhost:8000/api/ingest/extension \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "source_url": "https://example.com/test",
    "domain": "example.com",
    "title": "Test Article",
    "html_snapshot": "<html><body>Test</body></html>",
    "captured_at": "2025-12-25T12:00:00Z"
  }'
```

如果数据库正常运行，应该返回成功响应，而不是 503 错误。

## 故障排查

### Docker 相关问题

1. **Docker Desktop 未启动**
   - 打开 Applications，找到 Docker 并启动
   - 等待 Docker 图标在菜单栏显示为运行状态

2. **端口被占用**
   ```bash
   # 检查端口占用
   lsof -i :5432  # PostgreSQL
   lsof -i :9000  # MinIO
   
   # 如果被占用，可以修改 docker-compose.yml 中的端口映射
   ```

3. **权限问题**
   ```bash
   # 确保 Docker 有足够权限
   docker ps  # 应该能正常执行
   ```

### 数据库连接问题

1. **检查数据库是否运行**
   ```bash
   docker compose ps
   # postgres 服务应该是 "Up" 状态
   ```

2. **查看数据库日志**
   ```bash
   docker compose logs postgres
   ```

3. **检查数据库连接字符串**
   ```bash
   # 查看 backend/.env 文件
   cat backend/.env | grep DATABASE_URL
   ```

## 下一步

数据库服务启动后：
1. ✅ 后端 API 可以正常接收数据
2. ✅ 插件可以成功采集数据
3. ✅ 前端可以显示采集的文章
4. ✅ AI 处理管道可以正常工作

## 服务管理命令

```bash
# 启动服务
docker compose up -d

# 停止服务
docker compose down

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f

# 重启服务
docker compose restart

# 删除所有数据（危险！）
docker compose down -v
```

