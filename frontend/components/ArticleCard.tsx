/**
 * 文章卡片组件 - 优化版
 */
import Link from 'next/link'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import type { Article } from '@/lib/api'

interface ArticleCardProps {
  article: Article
}

// 从AI总结中提取第一句话作为Key Insight
function extractKeyInsight(summary: string | null): string | null {
  if (!summary) return null
  
  // 移除引用标记
  const cleanSummary = summary.replace(/\[Ref: \d+\]/g, '').trim()
  
  // 尝试提取第一句话（以句号、感叹号、问号结尾）
  const match = cleanSummary.match(/^[^。！？]+[。！？]/)
  if (match) {
    return match[0]
  }
  
  // 如果没有句号，取前150个字符
  return cleanSummary.length > 150 ? cleanSummary.substring(0, 150) + '...' : cleanSummary
}

// 从内容中提取概要（前2-3段）
function extractSummary(content: string | null, maxLength: number = 300): string | null {
  if (!content) return null
  
  // 按段落分割
  const paragraphs = content.split(/\n\s*\n/).filter(p => p.trim().length > 0)
  
  if (paragraphs.length === 0) {
    return content.length > maxLength ? content.substring(0, maxLength) + '...' : content
  }
  
  // 取前2-3段
  let summary = ''
  for (let i = 0; i < Math.min(3, paragraphs.length); i++) {
    const para = paragraphs[i].trim()
    if (summary.length + para.length > maxLength) {
      break
    }
    summary += (summary ? '\n\n' : '') + para
  }
  
  if (summary.length < content.length) {
    summary += '...'
  }
  
  return summary
}

// 从domain或origin_source获取资讯源显示名称
function getSourceName(domain: string | null, originSource: string | null): string {
  if (domain) {
    // 提取域名的主要部分
    const domainParts = domain.replace(/^https?:\/\//, '').split('.')
    if (domainParts.length >= 2) {
      const mainDomain = domainParts[domainParts.length - 2]
      // 首字母大写
      return mainDomain.charAt(0).toUpperCase() + mainDomain.slice(1)
    }
    return domain
  }
  
  // 根据origin_source返回显示名称
  if (originSource === 'Public_Scraper') return 'Public Scraper'
  if (originSource === 'Extension_Capture') return 'Extension'
  if (originSource === 'Manual_Import') return 'Manual Import'
  
  return originSource || 'Unknown'
}

// 从内容中提取可能的标签（简单实现，后续可以从后端获取）
function extractTags(content: string | null, summary: string | null): string[] {
  const tags: string[] = []
  const text = (content || '') + ' ' + (summary || '')
  
  // 关键词匹配（简单实现）
  const keywords = [
    '人工智能', 'AI', '早期风投', 'VC', 'PE', '私募股权',
    'PitchBook', 'PERE', '欧洲', '中国', '美国',
    'Fundraising', 'Valuation', 'IRR', 'LP', 'GP'
  ]
  
  keywords.forEach(keyword => {
    if (text.includes(keyword) && !tags.includes(keyword)) {
      tags.push(keyword)
    }
  })
  
  return tags.slice(0, 4) // 最多显示4个标签
}

export default function ArticleCard({ article }: ArticleCardProps) {
  const publishDate = article.publish_date 
    ? format(new Date(article.publish_date), 'yyyy-MM-dd')
    : null

  const keyInsight = extractKeyInsight(article.ai_summary)
  const contentSummary = extractSummary(article.content_text)
  const sourceName = getSourceName(article.domain, article.origin_source)
  const tags = extractTags(article.content_text, article.ai_summary)

  return (
    <div className="relative mb-8">
      {/* 时间轴线 */}
      <div className="absolute left-0 top-0 bottom-0 w-0.5 bg-gray-200"></div>
      
      {/* 时间轴点 */}
      <div className="absolute left-0 top-6 w-3 h-3 bg-blue-600 rounded-full -ml-1.5"></div>
      
      {/* 卡片内容 */}
      <div className="ml-8 bg-white rounded-lg p-6 hover:shadow-lg transition-shadow">
        {/* 来源和日期 */}
        <div className="flex items-center gap-4 text-sm text-gray-500 mb-4">
          <span className="font-medium">{sourceName}</span>
          {publishDate && <span>{publishDate}</span>}
        </div>

        {/* 标题 */}
        <h2 className="text-2xl font-bold text-gray-900 mb-4">
          {article.title}
        </h2>

        {/* Key Insight - 黄色高亮框 */}
        {keyInsight && (
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4 rounded">
            <p className="text-gray-800 italic leading-relaxed">
              "{keyInsight}"
            </p>
          </div>
        )}

        {/* 内容概要 */}
        {contentSummary && (
          <div className="text-gray-700 mb-4 leading-relaxed">
            <p className="whitespace-pre-line">{contentSummary}</p>
          </div>
        )}

        {/* 标签 */}
        {tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-4">
            {tags.map((tag, index) => (
              <span
                key={index}
                className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full"
              >
                {tag}
              </span>
            ))}
          </div>
        )}

        {/* 底部操作 */}
        <div className="flex justify-end mt-4">
          <Link
            href={`/articles/${article.id}`}
            className="text-blue-600 hover:text-blue-800 font-medium flex items-center gap-1"
          >
            深度分析
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </Link>
        </div>
      </div>
    </div>
  )
}
