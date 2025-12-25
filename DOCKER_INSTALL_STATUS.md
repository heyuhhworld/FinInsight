# Docker 安装状态

## 安装进度

✅ **Docker Desktop 安装包已下载**  
✅ **Docker.app 已复制到 Applications 文件夹**  
✅ **正在启动 Docker Desktop**  

## 下一步操作

### 1. 等待 Docker Desktop 启动

Docker Desktop 正在启动中，请：

1. **查看菜单栏**（屏幕右上角）
   - 找到 Docker 图标（鲸鱼图标 🐳）
   - 等待图标停止动画并稳定显示
   - 这通常需要 30-60 秒

2. **如果出现安全提示**
   - 点击 "打开" 或 "允许"
   - 如果需要，输入您的 Mac 密码

3. **首次启动设置**
   - Docker Desktop 可能会显示欢迎界面
   - 按照提示完成初始设置
   - 接受许可协议

### 2. 验证安装

在终端中运行以下命令验证安装：

```bash
# 检查 Docker 版本
docker --version

# 检查 Docker Compose 版本
docker compose version

# 应该看到版本号，例如：
# Docker version 24.0.0, build xxx
# Docker Compose version v2.20.0
```

### 3. 启动项目服务

安装成功后，启动 FinInsight 的数据库服务：

```bash
cd /Users/flora/Documents/CursorProject/FinInsight
docker compose up -d
```

### 4. 检查服务状态

```bash
docker compose ps
# 应该看到 postgres 和 minio 服务都在运行
```

### 5. 初始化数据库

```bash
cd backend
python3 -c "from app.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"
```

## 如果 Docker 启动失败

如果 Docker Desktop 无法启动：

1. **手动启动**
   - 打开 Finder
   - 进入 Applications 文件夹
   - 双击 Docker 图标

2. **检查系统要求**
   - macOS 版本应该是 10.15 或更高
   - 您的系统：macOS 15.6.1 ✅（满足要求）

3. **重启 Mac**
   - 有时需要重启才能完全启动 Docker

4. **查看错误信息**
   - 点击菜单栏的 Docker 图标
   - 查看是否有错误提示

## 常见问题

### Q: Docker 图标一直在动画
A: 这是正常的，首次启动需要一些时间。如果超过 5 分钟还在动画，请尝试重启 Docker Desktop。

### Q: 提示需要权限
A: Docker 需要系统权限来运行容器，这是正常的。输入您的 Mac 密码即可。

### Q: 如何知道 Docker 已启动？
A: 
- 菜单栏的 Docker 图标稳定（不是动画）
- 点击图标显示 "Docker Desktop is running"
- 终端命令 `docker --version` 可以执行

## 安装完成后

安装并启动 Docker 后，您就可以：

1. ✅ 启动数据库服务
2. ✅ 使用 Chrome 插件采集数据
3. ✅ 在前端查看采集的文章
4. ✅ 使用所有 FinInsight 功能

