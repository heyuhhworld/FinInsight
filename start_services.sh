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
