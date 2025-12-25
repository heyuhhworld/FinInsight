"""
配置管理模块
使用 pydantic-settings 管理环境变量
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://fininsight:fininsight@localhost:5432/fininsight"
    
    # MinIO/S3 配置
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "fininsight"
    MINIO_USE_SSL: bool = False
    
    # OpenAI 配置（标准 OpenAI）
    OPENAI_API_KEY: str = ""
    
    # Azure OpenAI 配置
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_MODEL_NAME: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-12-01-preview"
    
    # 使用 Azure OpenAI（如果设置为 True，将使用 Azure OpenAI 而不是标准 OpenAI）
    USE_AZURE_OPENAI: bool = False
    
    # 应用配置
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# 全局配置实例
settings = Settings()

