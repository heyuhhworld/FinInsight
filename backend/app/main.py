"""
FastAPI 应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import ingest, articles, charts, export

# 创建 FastAPI 应用
app = FastAPI(
    title="FinInsight API",
    description="金融资讯情报平台 API",
    version="1.0.0",
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(ingest.router, prefix="/api", tags=["ingest"])
app.include_router(articles.router, prefix="/api", tags=["articles"])
app.include_router(charts.router, prefix="/api", tags=["charts"])
app.include_router(export.router, prefix="/api", tags=["export"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "FinInsight API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

