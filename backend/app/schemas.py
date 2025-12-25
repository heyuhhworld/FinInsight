"""
Pydantic 请求/响应模型
"""
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID


# ========== 数据接收 API 模型 ==========

class ExtractedImageSchema(BaseModel):
    """提取的图片数据"""
    base64: str
    src_url: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class AssetSchema(BaseModel):
    """资源数据（兼容 WebCut 插件）"""
    type: str
    base64: Optional[str] = None
    src_url: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class IngestRequestSchema(BaseModel):
    """数据接收请求模型"""
    user_id: str
    source_url: str
    domain: str
    title: str
    html_snapshot: str
    captured_at: str
    assets: List[AssetSchema] = []
    extracted_images: List[ExtractedImageSchema] = []


class IngestResponseSchema(BaseModel):
    """数据接收响应模型"""
    success: bool
    message: str
    article_id: UUID
    stats: Dict[str, Any]


# ========== 文章 API 模型 ==========

class ArticleSummarySchema(BaseModel):
    """文章摘要（列表用）"""
    id: UUID
    title: str
    source_url: str
    domain: Optional[str]
    publish_date: Optional[datetime]
    author: Optional[str]
    ai_summary: Optional[str]
    content_text: Optional[str] = None  # 添加内容文本用于显示概要
    origin_source: Optional[str] = None  # 添加数据来源
    created_at: datetime
    chart_count: int = 0
    
    class Config:
        from_attributes = True


class ArticleDetailSchema(BaseModel):
    """文章详情"""
    id: UUID
    title: str
    source_url: str
    domain: Optional[str]
    publish_date: Optional[datetime]
    author: Optional[str]
    content_text: Optional[str]
    ai_summary: Optional[str]
    snapshot_html_path: str
    snapshot_pdf_path: Optional[str]
    origin_source: str
    user_id: str
    captured_at: datetime
    created_at: datetime
    updated_at: datetime
    
    # 关联数据
    chart_assets: List["ChartAssetSchema"] = []
    chunks: List["ChunkSchema"] = []
    
    class Config:
        from_attributes = True


class ChartAssetSchema(BaseModel):
    """图表资源模型"""
    id: UUID
    article_id: UUID
    image_path: str
    description: Optional[str]
    metadata_json: Optional[Dict[str, Any]]
    tags: Optional[List[str]]
    src_url: Optional[str]
    width: Optional[int]
    height: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChunkSchema(BaseModel):
    """文本切片模型"""
    id: UUID
    article_id: UUID
    text_content: str
    sequence_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ========== 图表搜索 API 模型 ==========

class ChartSearchRequestSchema(BaseModel):
    """图表搜索请求"""
    query: Optional[str] = None
    tags: Optional[List[str]] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class ChartSearchResponseSchema(BaseModel):
    """图表搜索响应"""
    charts: List[ChartAssetSchema]
    total: int
    limit: int
    offset: int


# ========== 导出 API 模型 ==========

class ExportPDFResponseSchema(BaseModel):
    """PDF 导出响应"""
    success: bool
    pdf_url: str
    expires_at: datetime

