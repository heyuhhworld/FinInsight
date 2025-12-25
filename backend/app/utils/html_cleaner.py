"""
HTML 清洗和文本提取工具
"""
from bs4 import BeautifulSoup
import re
from typing import Optional


def clean_html(html_content: str) -> str:
    """
    清洗 HTML，提取纯文本内容
    
    Args:
        html_content: 原始 HTML 内容
        
    Returns:
        清洗后的纯文本
    """
    soup = BeautifulSoup(html_content, 'lxml')
    
    # 移除脚本和样式标签
    for script in soup(["script", "style", "noscript"]):
        script.decompose()
    
    # 移除注释
    for comment in soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--')):
        comment.extract()
    
    # 提取文本
    text = soup.get_text(separator='\n', strip=True)
    
    # 清理多余的空白行
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    text = '\n'.join(lines)
    
    # 移除过多的连续空白
    text = re.sub(r'\s+', ' ', text)
    
    return text


def extract_metadata(html_content: str) -> dict:
    """
    从 HTML 中提取元数据
    
    Args:
        html_content: HTML 内容
        
    Returns:
        包含 title, author, publish_date 等的字典
    """
    soup = BeautifulSoup(html_content, 'lxml')
    
    metadata = {}
    
    # 提取标题
    title_tag = soup.find('title')
    if title_tag:
        metadata['title'] = title_tag.get_text(strip=True)
    
    # 提取作者（尝试多种常见的 meta 标签）
    author_selectors = [
        'meta[name="author"]',
        'meta[property="article:author"]',
        '[rel="author"]',
    ]
    for selector in author_selectors:
        author_tag = soup.select_one(selector)
        if author_tag:
            metadata['author'] = author_tag.get('content') or author_tag.get_text(strip=True)
            break
    
    # 提取发布日期（尝试多种常见的 meta 标签）
    date_selectors = [
        'meta[property="article:published_time"]',
        'meta[name="publish-date"]',
        'meta[name="date"]',
        'time[datetime]',
    ]
    for selector in date_selectors:
        date_tag = soup.select_one(selector)
        if date_tag:
            date_str = date_tag.get('content') or date_tag.get('datetime') or date_tag.get_text(strip=True)
            if date_str:
                metadata['publish_date'] = date_str
                break
    
    return metadata

