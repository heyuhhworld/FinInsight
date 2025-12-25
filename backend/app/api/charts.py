"""
图表 API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, text
import sqlalchemy as sa
from typing import Optional, List
from uuid import UUID

from app.database import get_db
from app.models import ChartAsset
from app.schemas import ChartAssetSchema, ChartSearchRequestSchema, ChartSearchResponseSchema
from app.services.storage import get_storage_service

router = APIRouter()


@router.get("/charts", response_model=ChartSearchResponseSchema)
async def search_charts(
    query: Optional[str] = Query(None, description="搜索关键词"),
    tags: Optional[str] = Query(None, description="标签（逗号分隔）"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    搜索图表
    
    Args:
        query: 搜索关键词（搜索描述）
        tags: 标签（逗号分隔）
        limit: 每页数量
        offset: 偏移量
        db: 数据库会话
        
    Returns:
        图表列表
    """
    try:
        chart_query = db.query(ChartAsset)
        
        # 按描述搜索
        if query:
            chart_query = chart_query.filter(
                ChartAsset.description.ilike(f"%{query}%")
            )
        
        # 按标签搜索
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
            if tag_list:
                # 使用 PostgreSQL JSONB 操作符搜索标签
                # 简化实现：检查 tags JSONB 字段是否包含任一标签
                from sqlalchemy import cast, String
                conditions = []
                for tag in tag_list:
                    # 使用 JSONB 文本包含搜索（简化版）
                    # 生产环境应使用 JSONB 操作符 @> 或 ?| 
                    conditions.append(
                        cast(ChartAsset.tags, String).ilike(f'%"{tag}"%')
                    )
                if conditions:
                    chart_query = chart_query.filter(
                        ChartAsset.tags.isnot(None)
                    ).filter(sa.or_(*conditions))
        
        # 获取总数
        total = chart_query.count()
        
        # 分页
        charts = chart_query.order_by(ChartAsset.created_at.desc()).offset(offset).limit(limit).all()
        
        return ChartSearchResponseSchema(
            charts=charts,
            total=total,
            limit=limit,
            offset=offset,
        )
    except Exception as e:
        # 数据库连接失败时返回空结果
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"数据库连接失败，返回空结果: {e}")
        return ChartSearchResponseSchema(
            charts=[],
            total=0,
            limit=limit,
            offset=offset,
        )


@router.get("/charts/{chart_id}", response_model=ChartAssetSchema)
async def get_chart(
    chart_id: UUID,
    db: Session = Depends(get_db),
):
    """
    获取图表详情
    
    Args:
        chart_id: 图表 ID
        db: 数据库会话
        
    Returns:
        图表详情
    """
    chart = db.query(ChartAsset).filter(ChartAsset.id == chart_id).first()
    
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")
    
    return chart


@router.get("/charts/{chart_id}/image-url")
async def get_chart_image_url(
    chart_id: UUID,
    db: Session = Depends(get_db),
):
    """
    获取图表图片的预签名 URL
    
    Args:
        chart_id: 图表 ID
        db: 数据库会话
        
    Returns:
        预签名 URL
    """
    chart = db.query(ChartAsset).filter(ChartAsset.id == chart_id).first()
    
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")
    
    storage = get_storage_service()
    url = storage.get_presigned_url(chart.image_path, expires_in=3600)
    
    return {"url": url, "expires_in": 3600}

