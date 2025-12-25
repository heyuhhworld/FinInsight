"""
文本分块和向量化工具
"""
from typing import List, Tuple
import tiktoken


# 使用 tiktoken 计算 token 数量
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 使用的编码


def chunk_text(text: str, max_tokens: int = 1000, overlap_tokens: int = 200) -> List[Tuple[str, int]]:
    """
    将文本分块
    
    Args:
        text: 要分块的文本
        max_tokens: 每个块的最大 token 数
        overlap_tokens: 重叠的 token 数
        
    Returns:
        包含 (chunk_text, sequence_index) 的元组列表
    """
    # 按段落分割
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    chunks = []
    current_chunk = []
    current_tokens = 0
    sequence_index = 0
    
    for paragraph in paragraphs:
        # 计算段落的 token 数
        para_tokens = len(encoding.encode(paragraph))
        
        # 如果单个段落就超过最大 token 数，需要进一步分割
        if para_tokens > max_tokens:
            # 先保存当前块
            if current_chunk:
                chunks.append(('\n\n'.join(current_chunk), sequence_index))
                sequence_index += 1
                current_chunk = []
                current_tokens = 0
            
            # 分割大段落
            words = paragraph.split()
            temp_chunk = []
            temp_tokens = 0
            
            for word in words:
                word_tokens = len(encoding.encode(word + ' '))
                if temp_tokens + word_tokens > max_tokens and temp_chunk:
                    chunks.append((' '.join(temp_chunk), sequence_index))
                    sequence_index += 1
                    # 保留重叠部分
                    overlap_text = ' '.join(temp_chunk[-overlap_tokens//10:])  # 粗略估算
                    temp_chunk = [overlap_text, word] if overlap_text else [word]
                    temp_tokens = len(encoding.encode(' '.join(temp_chunk)))
                else:
                    temp_chunk.append(word)
                    temp_tokens += word_tokens
            
            if temp_chunk:
                current_chunk = temp_chunk
                current_tokens = temp_tokens
        
        # 如果添加这个段落会超过限制，先保存当前块
        elif current_tokens + para_tokens > max_tokens and current_chunk:
            chunks.append(('\n\n'.join(current_chunk), sequence_index))
            sequence_index += 1
            
            # 保留重叠部分
            if overlap_tokens > 0 and len(current_chunk) > 1:
                overlap_paragraphs = current_chunk[-overlap_tokens//100:]  # 粗略估算
                current_chunk = overlap_paragraphs + [paragraph]
                current_tokens = len(encoding.encode('\n\n'.join(current_chunk)))
            else:
                current_chunk = [paragraph]
                current_tokens = para_tokens
        
        # 添加段落到当前块
        else:
            current_chunk.append(paragraph)
            current_tokens += para_tokens
    
    # 保存最后一个块
    if current_chunk:
        chunks.append(('\n\n'.join(current_chunk), sequence_index))
    
    return chunks


def count_tokens(text: str) -> int:
    """
    计算文本的 token 数量
    
    Args:
        text: 文本内容
        
    Returns:
        token 数量
    """
    return len(encoding.encode(text))

