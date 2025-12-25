"""
文章 API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from uuid import UUID

from app.database import get_db
from app.models import Article
from app.schemas import ArticleSummarySchema, ArticleDetailSchema
from app.services.storage import get_storage_service

router = APIRouter()


@router.get("/articles", response_model=List[ArticleSummarySchema])
async def get_articles(
    user_id: Optional[str] = Query(None, description="用户 ID"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    获取文章列表（时间轴）
    
    Args:
        user_id: 用户 ID（可选）
        limit: 每页数量
        offset: 偏移量
        db: 数据库会话
        
    Returns:
        文章列表
    """
    try:
        query = db.query(Article)
        
        if user_id:
            query = query.filter(Article.user_id == user_id)
        
        articles = query.order_by(desc(Article.publish_date), desc(Article.created_at)).offset(offset).limit(limit).all()
        
        # 转换为响应模型（包含图表数量）
        result = []
        for article in articles:
            article_dict = {
                "id": article.id,
                "title": article.title,
                "source_url": article.source_url,
                "domain": article.domain,
                "publish_date": article.publish_date,
                "author": article.author,
                "ai_summary": article.ai_summary,
                "content_text": article.content_text,
                "origin_source": article.origin_source.value if article.origin_source else None,
                "created_at": article.created_at,
                "chart_count": len(article.chart_assets),
            }
            result.append(ArticleSummarySchema(**article_dict))
        
        return result
    except Exception as e:
        # 数据库连接失败时返回空列表，而不是错误
        # 这样前端可以正常显示，只是没有数据
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"数据库连接失败，返回空列表: {e}")
        return []


@router.get("/articles/{article_id}", response_model=ArticleDetailSchema)
async def get_article(
    article_id: UUID,
    db: Session = Depends(get_db),
):
    """
    获取文章详情
    
    Args:
        article_id: 文章 ID
        db: 数据库会话
        
    Returns:
        文章详情
    """
    article = db.query(Article).filter(Article.id == article_id).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    return article


@router.get("/articles/{article_id}/html-url")
async def get_article_html_url(
    article_id: UUID,
    db: Session = Depends(get_db),
):
    """
    获取文章 HTML 快照的预签名 URL
    
    Args:
        article_id: 文章 ID
        db: 数据库会话
        
    Returns:
        预签名 URL
    """
    article = db.query(Article).filter(Article.id == article_id).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    storage = get_storage_service()
    url = storage.get_presigned_url(article.snapshot_html_path, expires_in=3600)
    
    return {"url": url, "expires_in": 3600}

