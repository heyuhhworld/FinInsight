"""
S3/MinIO 存储服务
"""
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
import base64
import uuid
from typing import Optional
from datetime import datetime, timedelta

from app.config import settings
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """存储服务类"""
    
    def __init__(self):
        """初始化 S3 客户端"""
        self.s3_client = boto3.client(
            's3',
            endpoint_url=f"{'https' if settings.MINIO_USE_SSL else 'http'}://{settings.MINIO_ENDPOINT}",
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            config=Config(signature_version='s3v4'),
        )
        self.bucket = settings.MINIO_BUCKET
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """确保存储桶存在"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket)
        except ClientError as e:
            # 存储桶不存在，创建它
            try:
                self.s3_client.create_bucket(Bucket=self.bucket)
            except Exception as create_error:
                # 如果创建失败（可能是连接问题），记录警告但不阻止应用启动
                import warnings
                logger.warning(f"无法连接到 MinIO 或创建存储桶: {create_error}. 存储功能将不可用。")
        except Exception as e:
            # 连接失败（MinIO 未运行），记录警告但不阻止应用启动
            logger.warning(f"无法连接到 MinIO: {e}. 存储功能将不可用。请确保 MinIO 服务已启动。")
    
    def save_html(self, html_content: str, article_id: str) -> str:
        """
        保存 HTML 内容到 S3
        
        Args:
            html_content: HTML 内容
            article_id: 文章 ID
            
        Returns:
            S3 路径
        """
        s3_path = f"articles/{article_id}/snapshot.html"
        
        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=s3_path,
            Body=html_content.encode('utf-8'),
            ContentType='text/html',
        )
        
        return s3_path
    
    def save_pdf(self, pdf_bytes: bytes, article_id: str) -> str:
        """
        保存 PDF 文件到 S3
        
        Args:
            pdf_bytes: PDF 字节数据
            article_id: 文章 ID
            
        Returns:
            S3 路径
        """
        s3_path = f"articles/{article_id}/snapshot.pdf"
        
        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=s3_path,
            Body=pdf_bytes,
            ContentType='application/pdf',
        )
        
        return s3_path
    
    def save_image(self, base64_image: str, chart_id: str) -> str:
        """
        保存图片到 S3
        
        Args:
            base64_image: Base64 编码的图片数据（data:image/png;base64,... 格式）
            chart_id: 图表 ID
            
        Returns:
            S3 路径
        """
        # 解析 base64 数据
        if ',' in base64_image:
            header, data = base64_image.split(',', 1)
            # 从 header 中提取文件扩展名
            if 'png' in header:
                ext = 'png'
            elif 'jpeg' in header or 'jpg' in header:
                ext = 'jpg'
            elif 'gif' in header:
                ext = 'gif'
            elif 'webp' in header:
                ext = 'webp'
            else:
                ext = 'png'  # 默认
        else:
            data = base64_image
            ext = 'png'
        
        # 解码 base64
        image_bytes = base64.b64decode(data)
        
        # 生成 S3 路径
        s3_path = f"charts/{chart_id}.{ext}"
        
        # 确定 ContentType
        content_type_map = {
            'png': 'image/png',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'gif': 'image/gif',
            'webp': 'image/webp',
        }
        content_type = content_type_map.get(ext, 'image/png')
        
        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=s3_path,
            Body=image_bytes,
            ContentType=content_type,
        )
        
        return s3_path
    
    def get_presigned_url(self, s3_path: str, expires_in: int = 3600) -> str:
        """
        获取预签名 URL（用于前端访问）
        
        Args:
            s3_path: S3 路径
            expires_in: 过期时间（秒），默认 1 小时
            
        Returns:
            预签名 URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket, 'Key': s3_path},
                ExpiresIn=expires_in,
            )
            return url
        except ClientError as e:
            raise Exception(f"生成预签名 URL 失败: {str(e)}")
    
    def get_object_url(self, s3_path: str) -> str:
        """
        获取对象的直接访问 URL（如果配置了公共访问）
        
        Args:
            s3_path: S3 路径
            
        Returns:
            直接访问 URL
        """
        protocol = 'https' if settings.MINIO_USE_SSL else 'http'
        return f"{protocol}://{settings.MINIO_ENDPOINT}/{self.bucket}/{s3_path}"


# 全局存储服务实例（延迟初始化，避免启动时连接失败）
_storage_service_instance = None

def get_storage_service() -> StorageService:
    """获取存储服务实例（单例模式，延迟初始化）"""
    global _storage_service_instance
    if _storage_service_instance is None:
        try:
            _storage_service_instance = StorageService()
        except Exception as e:
            import warnings
            logger.warning(f"存储服务初始化失败: {e}. 存储功能将不可用。")
            # 创建一个占位符对象，避免后续调用失败
            class DummyStorageService:
                def save_html(self, *args, **kwargs): raise Exception("存储服务未初始化")
                def save_pdf(self, *args, **kwargs): raise Exception("存储服务未初始化")
                def save_image(self, *args, **kwargs): raise Exception("存储服务未初始化")
                def get_presigned_url(self, *args, **kwargs): raise Exception("存储服务未初始化")
            _storage_service_instance = DummyStorageService()
    return _storage_service_instance

# 为了向后兼容，保留 storage_service 变量
storage_service = None  # 将在首次使用时初始化

