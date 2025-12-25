# Network Error 修复指南

## 问题描述
前端显示 "Network Error"，无法连接到后端 API。

## 已实施的修复

### 1. 改进错误处理
- 在 `api.ts` 中添加了响应拦截器，更好地处理网络错误
- 在 `Timeline.tsx` 中改进了错误消息显示

### 2. 添加超时设置
- API 客户端设置了 10 秒超时

## 可能的原因和解决方案

### 原因 1: 后端服务未运行
**检查**:
```bash
curl http://localhost:8000/health
```

**解决**: 如果返回错误，启动后端服务：
```bash
cd /Users/flora/Documents/CursorProject/FinInsight/backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 原因 2: 前端服务需要重启
**解决**: 重启前端服务以加载新的错误处理代码：
```bash
# 停止前端
lsof -ti:3000 | xargs kill

# 启动前端
cd /Users/flora/Documents/CursorProject/FinInsight/frontend
npm run dev
```

### 原因 3: 浏览器缓存问题
**解决**: 
1. 清除浏览器缓存
2. 硬刷新页面 (Cmd+Shift+R 或 Ctrl+Shift+R)
3. 打开浏览器开发者工具，查看 Network 标签页中的错误详情

### 原因 4: 防火墙或网络设置
**检查**: 确保端口 8000 和 3000 未被防火墙阻止

## 调试步骤

1. **检查后端服务状态**:
```bash
curl http://localhost:8000/api/articles
# 应该返回: []
```

2. **检查前端是否能访问后端**:
在浏览器控制台运行：
```javascript
fetch('http://localhost:8000/api/articles')
  .then(r => r.json())
  .then(console.log)
  .catch(console.error)
```

3. **查看浏览器控制台**:
- 打开浏览器开发者工具 (F12)
- 查看 Console 标签页的错误信息
- 查看 Network 标签页，找到失败的请求，查看详细信息

4. **检查前端日志**:
```bash
# 查看前端服务日志
# 在运行 npm run dev 的终端中查看输出
```

## 当前服务状态

- **后端**: http://localhost:8000 ✅
- **前端**: http://localhost:3000 ✅
- **CORS**: 已配置 ✅

## 如果问题仍然存在

1. 检查浏览器控制台的完整错误信息
2. 检查 Network 标签页中的请求详情
3. 确认后端服务日志中是否有错误
4. 尝试在浏览器中直接访问 http://localhost:8000/api/articles

