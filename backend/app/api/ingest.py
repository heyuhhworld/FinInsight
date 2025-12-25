"""
数据接收 API
接收 WebCut 插件发送的数据
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
import uuid
import json

from app.database import get_db
from app.models import Article, ChartAsset, OriginSource
from app.schemas import IngestRequestSchema, IngestResponseSchema
from app.services.storage import get_storage_service
from app.services.pdf_generator import get_pdf_generator
from app.services.ai_processor import ContentProcessor
from app.utils.html_cleaner import extract_metadata

router = APIRouter()


@router.post("/ingest/extension", response_model=IngestResponseSchema)
async def ingest_extension_data(
    data: IngestRequestSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    接收 Chrome Extension 发送的网页数据
    
    Args:
        data: 包含网页快照、元数据和资源的请求体
        background_tasks: FastAPI 后台任务
        db: 数据库会话
        
    Returns:
        成功响应，包含文章 ID 和统计信息
    """
    # 检查数据库连接
    try:
        db.execute(text("SELECT 1"))
    except Exception as db_error:
        raise HTTPException(
            status_code=503,
            detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {str(db_error)}"
        )
    
    try:
        # 解析捕获时间
        try:
            captured_at = datetime.fromisoformat(data.captured_at.replace('Z', '+00:00'))
        except:
            captured_at = datetime.now()
        
        # 提取元数据
        html_metadata = extract_metadata(data.html_snapshot)
        
        # 解析发布日期
        publish_date = None
        if html_metadata.get('publish_date'):
            try:
                publish_date = datetime.fromisoformat(html_metadata['publish_date'].replace('Z', '+00:00'))
            except:
                pass
        
        # 先生成 article ID，用于保存文件
        article_id = uuid.uuid4()
        
        # 保存 HTML 到 S3
        storage = get_storage_service()
        html_path = storage.save_html(data.html_snapshot, str(article_id))
        
        # 创建文章记录（指定 ID 和 snapshot_html_path）
        article = Article(
            id=article_id,  # 指定 ID
            title=data.title or html_metadata.get('title', 'Untitled'),
            source_url=data.source_url,
            domain=data.domain,
            author=html_metadata.get('author'),
            publish_date=publish_date,
            origin_source=OriginSource.EXTENSION_CAPTURE,
            user_id=data.user_id,
            captured_at=captured_at,
            snapshot_html_path=html_path,  # 设置 HTML 路径
        )
        
        db.add(article)
        db.flush()  # 获取 article.id（现在已经是预设的 ID）
        
        # 生成并保存 PDF
        try:
            pdf_generator = get_pdf_generator()
            pdf_bytes = pdf_generator.html_to_pdf(data.html_snapshot)
            pdf_path = storage.save_pdf(pdf_bytes, str(article.id))
            article.snapshot_pdf_path = pdf_path
        except Exception as e:
            print(f"PDF 生成失败: {e}")
            # PDF 生成失败不影响主流程
        
        db.commit()
        
        # 处理图片（优先使用 extracted_images）
        images_to_process = list(data.extracted_images) if data.extracted_images else []
        # 如果没有 extracted_images，尝试从 assets 中提取
        if not images_to_process:
            for asset in data.assets:
                if asset.type == "image" and asset.base64:
                    from app.schemas import ExtractedImageSchema
                    images_to_process.append(ExtractedImageSchema(
                        base64=asset.base64,
                        src_url=asset.src_url,
                        width=asset.width,
                        height=asset.height,
                    ))
        
        chart_count = 0
        for img_data in images_to_process:
            if not img_data.base64:
                continue
            
            try:
                chart_id = str(uuid.uuid4())
                storage = get_storage_service()
                image_path = storage.save_image(img_data.base64, chart_id)
                
                chart_asset = ChartAsset(
                    article_id=article.id,
                    image_path=image_path,
                    src_url=img_data.src_url,
                    width=img_data.width,
                    height=img_data.height,
                )
                db.add(chart_asset)
                chart_count += 1
            except Exception as e:
                print(f"保存图片失败: {e}")
        
        db.commit()
        
        # 触发后台 AI 处理任务
        background_tasks.add_task(process_article_async, str(article.id))
        
        return IngestResponseSchema(
            success=True,
            message="数据已成功接收，正在后台处理",
            article_id=article.id,
            stats={
                "html_size": len(data.html_snapshot),
                "images_saved": chart_count,
                "processing_status": "queued",
            },
        )
    
    except HTTPException:
        # 重新抛出 HTTP 异常（如数据库连接错误）
        raise
    except Exception as e:
        db.rollback()
        # 检查是否是数据库连接错误
        error_str = str(e)
        if "connection" in error_str.lower() or "psycopg2" in error_str.lower():
            raise HTTPException(
                status_code=503,
                detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {error_str}"
            )
        raise HTTPException(
            status_code=500,
            detail=f"处理数据时出错: {error_str}"
        )


def process_article_async(article_id: str):
    """
    异步处理文章的 AI 任务
    
    Args:
        article_id: 文章 ID
    """
    from app.database import SessionLocal
    
    print(f"[Background Task] 开始异步处理文章 (article_id: {article_id})")
    db = SessionLocal()
    try:
        processor = ContentProcessor()
        result = processor.process_article(db, article_id)
        print(f"[Background Task] 文章 {article_id} 处理完成: {result}")
    except Exception as e:
        print(f"[Background Task] 文章 {article_id} 处理失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def _process_ingest_data(
    data: IngestRequestSchema,
    db: Session,
    background_tasks: BackgroundTasks,
    origin_source: OriginSource = OriginSource.EXTENSION_CAPTURE,
) -> IngestResponseSchema:
    """
    处理导入数据的公共逻辑
    
    Args:
        data: 导入数据
        db: 数据库会话
        background_tasks: 后台任务
        origin_source: 数据来源
        
    Returns:
        导入响应
    """
    # 解析捕获时间
    try:
        captured_at = datetime.fromisoformat(data.captured_at.replace('Z', '+00:00'))
    except:
        captured_at = datetime.now()
    
    # 提取元数据
    html_metadata = extract_metadata(data.html_snapshot)
    
    # 解析发布日期
    publish_date = None
    if html_metadata.get('publish_date'):
        try:
            publish_date = datetime.fromisoformat(html_metadata['publish_date'].replace('Z', '+00:00'))
        except:
            pass
    
    # 创建文章记录
    article = Article(
        title=data.title or html_metadata.get('title', 'Untitled'),
        source_url=data.source_url,
        domain=data.domain,
        author=html_metadata.get('author'),
        publish_date=publish_date,
        origin_source=origin_source,
        user_id=data.user_id,
        captured_at=captured_at,
    )
    
    db.add(article)
    db.flush()  # 获取 article.id
    
    # 保存 HTML 到 S3
    storage = get_storage_service()
    html_path = storage.save_html(data.html_snapshot, str(article.id))
    article.snapshot_html_path = html_path
    
    # 生成并保存 PDF
    try:
        pdf_generator = get_pdf_generator()
        pdf_bytes = pdf_generator.html_to_pdf(data.html_snapshot)
        pdf_path = storage.save_pdf(pdf_bytes, str(article.id))
        article.snapshot_pdf_path = pdf_path
    except Exception as e:
        print(f"PDF 生成失败: {e}")
        # PDF 生成失败不影响主流程
    
    db.commit()
    
    # 处理图片（优先使用 extracted_images）
    images_to_process = list(data.extracted_images) if data.extracted_images else []
    # 如果没有 extracted_images，尝试从 assets 中提取
    if not images_to_process:
        for asset in data.assets:
            if asset.type == "image" and asset.base64:
                from app.schemas import ExtractedImageSchema
                images_to_process.append(ExtractedImageSchema(
                    base64=asset.base64,
                    src_url=asset.src_url,
                    width=asset.width,
                    height=asset.height,
                ))
    
    chart_count = 0
    for img_data in images_to_process:
        if not img_data.base64:
            continue
        
        try:
            chart_id = str(uuid.uuid4())
            storage = get_storage_service()
            image_path = storage.save_image(img_data.base64, chart_id)
            
            chart_asset = ChartAsset(
                article_id=article.id,
                image_path=image_path,
                src_url=img_data.src_url,
                width=img_data.width,
                height=img_data.height,
            )
            db.add(chart_asset)
            chart_count += 1
        except Exception as e:
            print(f"保存图片失败: {e}")
    
    db.commit()
    
    # 触发后台 AI 处理任务
    background_tasks.add_task(process_article_async, str(article.id))
    
    return IngestResponseSchema(
        success=True,
        message="数据已成功接收，正在后台处理",
        article_id=article.id,
        stats={
            "html_size": len(data.html_snapshot),
            "images_saved": chart_count,
            "processing_status": "queued",
        },
    )


@router.post("/ingest/json", response_model=IngestResponseSchema)
async def ingest_json_data(
    data: IngestRequestSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    手动导入 JSON 数据（通过 JSON body）
    
    Args:
        data: 包含网页快照、元数据和资源的 JSON 数据
        background_tasks: FastAPI 后台任务
        db: 数据库会话
        
    Returns:
        成功响应，包含文章 ID 和统计信息
    """
    # 检查数据库连接
    try:
        db.execute(text("SELECT 1"))
    except Exception as db_error:
        raise HTTPException(
            status_code=503,
            detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {str(db_error)}"
        )
    
    try:
        return _process_ingest_data(
            data=data,
            db=db,
            background_tasks=background_tasks,
            origin_source=OriginSource.MANUAL_IMPORT,
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        error_str = str(e)
        if "connection" in error_str.lower() or "psycopg2" in error_str.lower():
            raise HTTPException(
                status_code=503,
                detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {error_str}"
            )
        raise HTTPException(
            status_code=500,
            detail=f"处理数据时出错: {error_str}"
        )


@router.post("/ingest/json-file", response_model=IngestResponseSchema)
async def ingest_json_file(
    file: UploadFile = File(..., description="JSON 文件"),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
):
    """
    手动导入 JSON 文件（通过文件上传）
    
    Args:
        file: 上传的 JSON 文件
        background_tasks: FastAPI 后台任务
        db: 数据库会话
        
    Returns:
        成功响应，包含文章 ID 和统计信息
    """
    # 检查数据库连接
    try:
        db.execute(text("SELECT 1"))
    except Exception as db_error:
        raise HTTPException(
            status_code=503,
            detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {str(db_error)}"
        )
    
    # 验证文件类型
    if not file.filename.endswith('.json'):
        raise HTTPException(
            status_code=400,
            detail="只支持 JSON 文件格式"
        )
    
    try:
        # 读取文件内容
        content = await file.read()
        file_content = content.decode('utf-8')
        
        # 解析 JSON
        try:
            json_data = json.loads(file_content)
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=400,
                detail=f"JSON 格式错误: {str(e)}"
            )
        
        # 转换为 IngestRequestSchema
        try:
            data = IngestRequestSchema(**json_data)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"数据格式错误: {str(e)}"
            )
        
        return _process_ingest_data(
            data=data,
            db=db,
            background_tasks=background_tasks,
            origin_source=OriginSource.MANUAL_IMPORT,
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        error_str = str(e)
        if "connection" in error_str.lower() or "psycopg2" in error_str.lower():
            raise HTTPException(
                status_code=503,
                detail=f"数据库服务未运行。请启动 PostgreSQL 数据库服务。错误详情: {error_str}"
            )
        raise HTTPException(
            status_code=500,
            detail=f"处理文件时出错: {error_str}"
        )

