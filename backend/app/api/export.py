"""
导出 API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Article
from app.services.storage import get_storage_service

router = APIRouter()


@router.get("/articles/{article_id}/export-pdf")
async def export_article_pdf(
    article_id: UUID,
    db: Session = Depends(get_db),
):
    """
    导出文章为 PDF
    
    Args:
        article_id: 文章 ID
        db: 数据库会话
        
    Returns:
        PDF 预签名 URL
    """
    article = db.query(Article).filter(Article.id == article_id).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    if not article.snapshot_pdf_path:
        raise HTTPException(status_code=404, detail="PDF 文件不存在")
    
    # 生成预签名 URL（有效期 1 小时）
    storage = get_storage_service()
    pdf_url = storage.get_presigned_url(
        article.snapshot_pdf_path,
        expires_in=3600
    )
    
    expires_at = datetime.now() + timedelta(seconds=3600)
    
    return {
        "success": True,
        "pdf_url": pdf_url,
        "expires_at": expires_at.isoformat(),
    }
