"""
PDF 生成服务
使用 Playwright 将 HTML 转换为 PDF
"""
from playwright.sync_api import sync_playwright
from typing import Optional
import io

from app.config import settings


class PDFGenerator:
    """PDF 生成器类"""
    
    def __init__(self):
        """初始化 PDF 生成器"""
        self.playwright = None
        self.browser = None
    
    def _ensure_playwright_installed(self):
        """确保 Playwright 浏览器已安装"""
        if self.playwright is None:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=True)
    
    def html_to_pdf(self, html_content: str, options: Optional[dict] = None) -> bytes:
        """
        将 HTML 内容转换为 PDF
        
        Args:
            html_content: HTML 内容
            options: PDF 生成选项
            
        Returns:
            PDF 字节数据
        """
        self._ensure_playwright_installed()
        
        # 默认选项
        default_options = {
            'format': 'A4',
            'print_background': True,
            'margin': {
                'top': '20mm',
                'right': '20mm',
                'bottom': '20mm',
                'left': '20mm',
            },
        }
        
        if options:
            default_options.update(options)
        
        # 创建新页面
        page = self.browser.new_page()
        
        try:
            # 设置内容
            page.set_content(html_content, wait_until='networkidle')
            
            # 生成 PDF
            pdf_bytes = page.pdf(**default_options)
            
            return pdf_bytes
        finally:
            page.close()
    
    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
            self.playwright = None
            self.browser = None


# 全局 PDF 生成器实例（延迟初始化）
_pdf_generator: Optional[PDFGenerator] = None


def get_pdf_generator() -> PDFGenerator:
    """获取 PDF 生成器实例（单例模式，延迟初始化）"""
    global _pdf_generator
    if _pdf_generator is None:
        try:
            _pdf_generator = PDFGenerator()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"PDF 生成器初始化失败: {e}. PDF 生成功能将不可用。")
            # 创建一个占位符对象
            class DummyPDFGenerator:
                def html_to_pdf(self, *args, **kwargs): 
                    raise Exception("PDF 生成器未初始化，请安装 playwright: pip install playwright && playwright install chromium")
                def close(self): pass
            _pdf_generator = DummyPDFGenerator()
    return _pdf_generator

