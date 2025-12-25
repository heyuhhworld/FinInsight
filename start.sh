#!/bin/bash
# FinInsight 应用启动脚本

echo "🚀 启动 FinInsight 应用..."

# 检查 Docker 是否运行
if ! docker ps >/dev/null 2>&1; then
    echo "❌ Docker 未运行，请先启动 Docker Desktop"
    exit 1
fi

# 启动 Docker 服务（如果未运行）
cd "$(dirname "$0")"
echo "📦 检查数据库服务..."
if ! docker compose ps | grep -q "Up"; then
    echo "启动数据库服务..."
    docker compose up -d
    sleep 5
fi

# 检查后端服务
echo "🔧 检查后端服务..."
if ! lsof -ti:8000 >/dev/null 2>&1; then
    echo "启动后端服务..."
    cd backend
    nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > /tmp/fininsight_backend.log 2>&1 &
    cd ..
    sleep 3
fi

# 检查前端服务
echo "🎨 检查前端服务..."
if ! lsof -ti:3000 >/dev/null 2>&1; then
    echo "启动前端服务..."
    cd frontend
    nohup npm run dev > /tmp/fininsight_frontend.log 2>&1 &
    cd ..
    sleep 5
fi

echo ""
echo "✅ 所有服务已启动！"
echo ""
echo "📊 访问地址:"
echo "  - 前端界面: http://localhost:3000"
echo "  - 后端 API: http://localhost:8000"
echo "  - API 文档: http://localhost:8000/docs"
echo "  - MinIO 控制台: http://localhost:9001 (用户名: minioadmin, 密码: minioadmin)"
echo ""
echo "📝 查看日志:"
echo "  - 后端: tail -f /tmp/fininsight_backend.log"
echo "  - 前端: tail -f /tmp/fininsight_frontend.log"
