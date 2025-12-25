"""
SQLAlchemy 数据模型定义
"""
from sqlalchemy import Column, String, Text, DateTime, Enum, Integer, ForeignKey, JSON, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import enum
import uuid

from app.database import Base


class OriginSource(str, enum.Enum):
    """数据来源枚举"""
    EXTENSION_CAPTURE = "Extension_Capture"
    EMAIL_PARSER = "Email_Parser"
    PUBLIC_SCRAPER = "Public_Scraper"
    MANUAL_IMPORT = "Manual_Import"


class Article(Base):
    """
    资讯主表
    """
    __tablename__ = "articles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(500), nullable=False, index=True)
    source_url = Column(String(2000), nullable=False, unique=True, index=True)
    author = Column(String(200), nullable=True)
    publish_date = Column(DateTime(timezone=True), nullable=True, index=True)
    
    # 清洗后的纯文本内容
    content_text = Column(Text, nullable=True)
    
    # S3 路径
    snapshot_html_path = Column(String(500), nullable=False)
    snapshot_pdf_path = Column(String(500), nullable=True)
    
    # 数据来源
    origin_source = Column(Enum(OriginSource), nullable=False, default=OriginSource.EXTENSION_CAPTURE)
    
    # 用户标识（MVP 阶段不使用认证，直接用 user_id）
    user_id = Column(String(100), nullable=False, index=True)
    
    # AI 生成的总结
    ai_summary = Column(Text, nullable=True)
    
    # 元数据
    domain = Column(String(200), nullable=True, index=True)
    captured_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    
    # 关联关系
    chart_assets = relationship("ChartAsset", back_populates="article", cascade="all, delete-orphan")
    chunks = relationship("Chunk", back_populates="article", cascade="all, delete-orphan")
    
    # 索引
    __table_args__ = (
        Index("idx_articles_user_publish", "user_id", "publish_date"),
    )


class ChartAsset(Base):
    """
    独立图表库
    """
    __tablename__ = "chart_assets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(UUID(as_uuid=True), ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # S3 路径
    image_path = Column(String(500), nullable=False)
    
    # AI 生成的描述和元数据
    description = Column(Text, nullable=True)
    metadata_json = Column(JSONB, nullable=True)  # 存储 X轴、Y轴、数值趋势等结构化数据
    
    # 标签（如：#Valuation, #Fundraising）
    tags = Column(JSONB, nullable=True)  # 存储标签数组
    
    # 图片元数据
    src_url = Column(String(2000), nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    
    # 关联关系
    article = relationship("Article", back_populates="chart_assets")
    
    # 索引（JSONB 支持 GIN 索引）
    __table_args__ = (
        Index("idx_charts_tags", "tags", postgresql_using="gin"),
    )


class Chunk(Base):
    """
    RAG 切片表
    """
    __tablename__ = "chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(UUID(as_uuid=True), ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # 文本内容
    text_content = Column(Text, nullable=False)
    
    # 向量嵌入（OpenAI text-embedding-3-small 使用 1536 维）
    embedding_vector = Column(Vector(1536), nullable=True)
    
    # 序列索引（用于精确定位原文位置）
    sequence_index = Column(Integer, nullable=False)
    
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    
    # 关联关系
    article = relationship("Article", back_populates="chunks")
    
    # 索引
    __table_args__ = (
        Index("idx_chunks_article_sequence", "article_id", "sequence_index"),
        Index("idx_chunks_embedding", "embedding_vector", postgresql_using="ivfflat"),
    )

