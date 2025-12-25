# Services
from .storage import StorageService, get_storage_service
from .pdf_generator import PDFGenerator, get_pdf_generator
from .ai_processor import ContentProcessor

# 为了向后兼容
def storage_service():
    """获取存储服务实例"""
    return get_storage_service()

__all__ = [
    "StorageService",
    "get_storage_service",
    "storage_service",
    "PDFGenerator",
    "get_pdf_generator",
    "ContentProcessor",
]
