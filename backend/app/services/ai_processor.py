"""
AI 处理管道
ContentProcessor 类负责处理文章内容
"""
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from openai import OpenAI, AzureOpenAI
import json

from app.models import Article, ChartAsset, Chunk
from app.utils.html_cleaner import clean_html
from app.utils.chunking import chunk_text
from app.config import settings


class ContentProcessor:
    """内容处理器类"""
    
    def __init__(self):
        """初始化 OpenAI 客户端（支持标准 OpenAI 和 Azure OpenAI）"""
        if settings.USE_AZURE_OPENAI:
            # 使用 Azure OpenAI
            if not settings.AZURE_OPENAI_ENDPOINT or not settings.AZURE_OPENAI_API_KEY:
                raise ValueError("Azure OpenAI 配置不完整，请设置 AZURE_OPENAI_ENDPOINT 和 AZURE_OPENAI_API_KEY")
            self.client = AzureOpenAI(
                api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
            )
            self.deployment_name = settings.AZURE_OPENAI_DEPLOYMENT or settings.AZURE_OPENAI_MODEL_NAME
        else:
            # 使用标准 OpenAI
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY 未配置")
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.deployment_name = None
    
    def process_article(self, db: Session, article_id: str) -> dict:
        """
        处理文章的主流程
        
        Args:
            db: 数据库会话
            article_id: 文章 ID
            
        Returns:
            处理结果统计
        """
        print(f"[AI Processor] 开始处理文章 (article_id: {article_id})")
        # 获取文章
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise ValueError(f"文章 {article_id} 不存在")
        
        # 从 S3 读取 HTML
        from app.services.storage import get_storage_service
        storage = get_storage_service()
        html_content = self._get_html_from_s3(article.snapshot_html_path, storage)
        
        # Step A: 文本处理和分块
        content_text = clean_html(html_content)
        article.content_text = content_text
        db.commit()
        
        # 分块
        chunks_data = chunk_text(content_text)
        
        # 生成嵌入向量
        chunk_texts = [chunk[0] for chunk in chunks_data]
        embeddings = self.generate_embeddings(chunk_texts)
        
        # 保存 chunks
        for (chunk_text, seq_idx), embedding in zip(chunks_data, embeddings):
            chunk = Chunk(
                article_id=article.id,
                text_content=chunk_text,
                embedding_vector=embedding,
                sequence_index=seq_idx,
            )
            db.add(chunk)
        
        db.commit()
        
        # Step B: 图表分析
        chart_assets = db.query(ChartAsset).filter(ChartAsset.article_id == article.id).all()
        chart_count = 0
        for chart_asset in chart_assets:
            try:
                self.analyze_chart(db, chart_asset)
                chart_count += 1
            except Exception as e:
                print(f"分析图表 {chart_asset.id} 失败: {e}")
        
        # Step C: 生成总结
        summary = self.generate_summary(article, chunks_data)
        article.ai_summary = summary
        
        db.commit()
        
        return {
            "chunks_created": len(chunks_data),
            "charts_analyzed": chart_count,
            "summary_generated": True,
        }
    
    def _get_html_from_s3(self, s3_path: str, storage) -> str:
        """从 S3 读取 HTML 内容"""
        response = storage.s3_client.get_object(
            Bucket=storage.bucket,
            Key=s3_path,
        )
        return response['Body'].read().decode('utf-8')
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        生成文本嵌入向量
        
        Args:
            texts: 文本列表
            
        Returns:
            嵌入向量列表
        """
        # Azure OpenAI 需要使用 deployment_name，标准 OpenAI 使用 model
        model_or_deployment = self.deployment_name if self.deployment_name else "text-embedding-3-small"
        response = self.client.embeddings.create(
            model=model_or_deployment,
            input=texts,
        )
        return [item.embedding for item in response.data]
    
    def analyze_chart(self, db: Session, chart_asset: ChartAsset):
        """
        分析图表（使用 Vision API）
        
        Args:
            db: 数据库会话
            chart_asset: 图表资源对象
        """
        # 从 S3 获取图片 URL
        from app.services.storage import get_storage_service
        storage = get_storage_service()
        image_url = storage.get_presigned_url(chart_asset.image_path, expires_in=3600)
        
        # 调用 Vision API
        # Azure OpenAI 需要使用 deployment_name，标准 OpenAI 使用 model
        model_or_deployment = self.deployment_name if self.deployment_name else "gpt-4-vision-preview"
        response = self.client.chat.completions.create(
            model=model_or_deployment,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """请分析这张图表，提供以下信息：
1. 图表描述（中文）
2. 图表类型（折线图、柱状图、饼图等）
3. X轴标签和单位
4. Y轴标签和单位
5. 主要数据趋势
6. 相关标签（如 #Valuation, #Fundraising, #IRR 等）

请以 JSON 格式返回，格式如下：
{
  "description": "图表描述",
  "chart_type": "图表类型",
  "x_axis": {"label": "X轴标签", "unit": "单位"},
  "y_axis": {"label": "Y轴标签", "unit": "单位"},
  "trends": ["趋势1", "趋势2"],
  "tags": ["标签1", "标签2"]
}"""
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": image_url}
                        }
                    ]
                }
            ],
            max_completion_tokens=1000,
        )
        
        # 解析响应
        content = response.choices[0].message.content
        
        # 尝试提取 JSON
        try:
            # 如果响应包含代码块，提取 JSON 部分
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
            else:
                json_str = content.strip()
            
            # 尝试找到 JSON 对象
            start_idx = json_str.find('{')
            end_idx = json_str.rfind('}')
            if start_idx != -1 and end_idx != -1:
                json_str = json_str[start_idx:end_idx+1]
            
            chart_data = json.loads(json_str)
            
            # 更新图表资源
            chart_asset.description = chart_data.get("description", "")
            chart_asset.metadata_json = {
                "chart_type": chart_data.get("chart_type"),
                "x_axis": chart_data.get("x_axis"),
                "y_axis": chart_data.get("y_axis"),
                "trends": chart_data.get("trends", []),
            }
            chart_asset.tags = chart_data.get("tags", [])
            
            db.commit()
        except json.JSONDecodeError as e:
            # 如果 JSON 解析失败，至少保存描述
            chart_asset.description = content[:1000]  # 限制长度
            db.commit()
            print(f"图表分析 JSON 解析失败，仅保存描述: {e}")
    
    def generate_summary(self, article: Article, chunks: List[Tuple[str, int]]) -> str:
        """
        生成文章总结（带引用标记）
        
        Args:
            article: 文章对象
            chunks: 文本块列表（包含 sequence_index）
            
        Returns:
            带引用标记的总结文本
        """
        # 检查文章是否超过 6 个月
        validity_warning = ""
        if article.publish_date:
            try:
                if article.publish_date.tzinfo:
                    now = datetime.now(article.publish_date.tzinfo)
                else:
                    now = datetime.now()
                days_old = (now - article.publish_date).days
                if days_old > 180:
                    validity_warning = "⚠️ 历史数据预警：本文档发布时间超过 6 个月，信息可能已过时。\n\n"
            except Exception:
                pass
        
        # 准备提示词
        chunks_text = "\n\n---\n\n".join([
            f"[Chunk {i}]\n{chunk[0]}" for i, chunk in enumerate(chunks, 1)
        ])
        
        # 限制 chunks_text 长度避免超出 token 限制
        max_chunk_length = 8000
        chunks_text_limited = chunks_text[:max_chunk_length] if len(chunks_text) > max_chunk_length else chunks_text
        
        prompt = f"""请为以下文章生成中文总结。要求：
1. 总结要简洁明了，突出关键信息
2. 在总结的关键句后添加引用标记，格式为 [Ref: chunk_id]，其中 chunk_id 是对应的块编号（1, 2, 3...）
3. 总结长度控制在 300-500 字

文章标题：{article.title}
文章来源：{article.domain}

文章内容：
{chunks_text_limited}

请生成总结："""
        
        # Azure OpenAI 需要使用 deployment_name，标准 OpenAI 使用 model
        model_or_deployment = self.deployment_name if self.deployment_name else "gpt-4"
        print(f"[AI Processor] 开始生成文章总结 (article_id: {article.id}, model: {model_or_deployment})")
        try:
            response = self.client.chat.completions.create(
                model=model_or_deployment,
                messages=[
                    {"role": "system", "content": "你是一位金融资讯分析师，擅长总结和分析私募股权（PE/VC）领域的资讯。"},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=1000,
                temperature=0.7,
            )
            summary = response.choices[0].message.content.strip()
            print(f"[AI Processor] 文章总结生成成功 (article_id: {article.id}, summary_length: {len(summary)})")
        except Exception as e:
            print(f"[AI Processor] 文章总结生成失败 (article_id: {article.id}): {e}")
            raise
        
        # 添加有效性警告
        if validity_warning:
            summary = validity_warning + summary
        
        return summary
    
    def check_validity(self, publish_date: Optional[datetime]) -> bool:
        """
        检查文章是否超过 6 个月
        
        Args:
            publish_date: 发布日期
            
        Returns:
            True 如果超过 6 个月，False 否则
        """
        if not publish_date:
            return False
        
        days_old = (datetime.now(publish_date.tzinfo) - publish_date).days
        return days_old > 180

