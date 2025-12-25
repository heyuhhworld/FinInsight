# 插件采集数据失败修复

## 问题描述
Chrome 插件（WebCut）在采集数据时失败，显示错误：
- "采集失败: 无法发送数据到后台服务: API 返回错误"
- HTTP 500 错误
- PostgreSQL 连接失败

## 根本原因
`/api/ingest/extension` 接口在数据库未连接时返回 500 错误，而不是友好的错误提示。

## 修复方案

### 1. 改进错误处理
- 在接口开始时检查数据库连接
- 如果数据库未连接，返回 503（服务不可用）而不是 500（内部服务器错误）
- 提供清晰的错误消息，指导用户启动数据库服务

### 2. 修改的代码
**文件**: `backend/app/api/ingest.py`

**主要改动**:
1. 在函数开始时添加数据库连接检查
2. 改进异常处理，区分数据库连接错误和其他错误
3. 返回更友好的错误消息

## 当前状态

✅ **后端服务**: 运行中
✅ **错误处理**: 已改进
⚠️ **数据库**: 需要启动 PostgreSQL

## 测试方法

### 1. 测试数据库未连接时的错误处理
```bash
# 确保数据库未运行
# 然后测试 API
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

**预期结果**: 返回 503 错误，消息包含 "数据库服务未运行"

### 2. 启动数据库后测试
```bash
# 启动 Docker 服务
cd /Users/flora/Documents/CursorProject/FinInsight
docker compose up -d

# 等待数据库启动后，再次测试 API
```

## 下一步操作

1. **启动数据库服务**:
   ```bash
   cd /Users/flora/Documents/CursorProject/FinInsight
   docker compose up -d
   ```

2. **初始化数据库表**:
   ```bash
   cd backend
   python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
   ```

3. **测试插件采集**:
   - 打开 Chrome 插件
   - 配置 API Endpoint: `http://localhost:8000/api/ingest/extension`
   - 配置 User ID
   - 点击"采集并保存"按钮

## 错误消息说明

### 数据库未连接
- **状态码**: 503 (Service Unavailable)
- **消息**: "数据库服务未运行。请启动 PostgreSQL 数据库服务。"

### 其他错误
- **状态码**: 500 (Internal Server Error)
- **消息**: "处理数据时出错: [具体错误信息]"

## 插件配置

确保插件配置正确：
- **API Endpoint**: `http://localhost:8000/api/ingest/extension`
- **User ID**: 任意字符串（用于标识用户）

## 故障排查

如果插件仍然失败：

1. **检查后端服务**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **检查数据库连接**:
   ```bash
   docker ps | grep postgres
   ```

3. **查看后端日志**:
   ```bash
   tail -f /tmp/fininsight_backend.log
   ```

4. **检查插件配置**:
   - 打开 Chrome 插件弹窗
   - 确认 API Endpoint 和 User ID 已配置
   - 点击"检查连接"按钮

