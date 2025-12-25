# 已修复的问题

## 问题 1: 404 错误 - API 路由未找到

**原因**: 后端服务在启动时，`storage_service` 在模块级别初始化，尝试连接 MinIO，但 MinIO 未运行，导致整个应用无法启动。

**修复**:
1. 将 `storage_service` 改为延迟初始化（使用 `get_storage_service()` 函数）
2. 在连接失败时记录警告但不阻止应用启动
3. 更新所有使用 `storage_service` 的地方改为调用 `get_storage_service()`

**文件修改**:
- `backend/app/services/storage.py` - 延迟初始化
- `backend/app/api/articles.py` - 使用 `get_storage_service()`
- `backend/app/api/charts.py` - 使用 `get_storage_service()`
- `backend/app/api/export.py` - 使用 `get_storage_service()`
- `backend/app/api/ingest.py` - 使用 `get_storage_service()`
- `backend/app/services/ai_processor.py` - 使用 `get_storage_service()`

## 问题 2: Playwright 模块未安装

**原因**: PDF 生成器在导入时初始化，但 playwright 未安装。

**修复**:
1. PDF 生成器也改为延迟初始化
2. 在初始化失败时创建占位符对象

**文件修改**:
- `backend/app/services/pdf_generator.py` - 延迟初始化

## 当前状态

✅ **后端服务**: 可以正常启动（即使 MinIO 未运行）
✅ **API 路由**: 所有路由已正确注册
✅ **前端服务**: 运行中

## 已验证的路由

- `/api/articles` ✅
- `/api/articles/{id}` ✅
- `/api/charts` ✅
- `/api/ingest/extension` ✅
- `/health` ✅

## 注意事项

1. **存储功能**: 如果 MinIO 未运行，存储相关功能会失败，但不会阻止应用启动
2. **PDF 生成**: 如果 playwright 未安装，PDF 生成会失败，但不影响其他功能
3. **数据库**: 如果 PostgreSQL 未运行，查询 API 会失败，但不影响应用启动

## 下一步

1. 安装 Docker Desktop
2. 启动 Docker 服务: `docker compose up -d`
3. 配置 OpenAI API Key
4. 初始化数据库表

