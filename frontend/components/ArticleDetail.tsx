/**
 * 文章详情组件 - Split Screen 布局
 */
'use client'

import { useState, useEffect, useRef } from 'react'
import { useParams } from 'next/navigation'
import { getArticle, getArticleHtmlUrl, type ArticleDetail } from '@/lib/api'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import ExportButton from './ExportButton'

export default function ArticleDetailComponent() {
  const params = useParams()
  const articleId = params.id as string
  
  const [article, setArticle] = useState<ArticleDetail | null>(null)
  const [htmlUrl, setHtmlUrl] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isPolling, setIsPolling] = useState(false)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const iframeRef = useRef<HTMLIFrameElement>(null)
  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null)

  // 加载文章数据
  const loadArticle = async (showLoading = true) => {
    try {
      if (showLoading) setLoading(true)
      const [articleData, htmlUrlData] = await Promise.all([
        getArticle(articleId),
        getArticleHtmlUrl(articleId),
      ])
      setArticle(articleData)
      setHtmlUrl(htmlUrlData)
      
      // 如果没有 AI 总结，开始轮询
      if (!articleData.ai_summary && !pollingIntervalRef.current) {
        startPolling()
      } else if (articleData.ai_summary && pollingIntervalRef.current) {
        // 如果有 AI 总结了，停止轮询
        stopPolling()
      }
    } catch (err: any) {
      setError(err.message || '加载失败')
    } finally {
      if (showLoading) setLoading(false)
      setIsRefreshing(false)
    }
  }

  // 开始轮询检查 AI 总结
  const startPolling = () => {
    if (pollingIntervalRef.current) return // 已经在轮询中
    
    setIsPolling(true)
    pollingIntervalRef.current = setInterval(() => {
      loadArticle(false) // 不显示加载状态
    }, 5000) // 每 5 秒检查一次
  }

  // 停止轮询
  const stopPolling = () => {
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current)
      pollingIntervalRef.current = null
      setIsPolling(false)
    }
  }

  // 手动刷新
  const handleRefresh = async () => {
    setIsRefreshing(true)
    await loadArticle(false)
  }

  useEffect(() => {
    if (articleId) {
      loadArticle()
    }
    
    // 清理函数：组件卸载时停止轮询
    return () => {
      stopPolling()
    }
  }, [articleId])

  // 处理引用标记点击
  const handleRefClick = (chunkId: string) => {
    if (!iframeRef.current || !article) return
    
    // 找到对应的 chunk
    const chunk = article.chunks.find(c => c.id === chunkId)
    if (!chunk) return
    
    // 尝试在 iframe 中定位到对应文本
    // 注意：由于跨域限制，可能需要其他方法
    const iframe = iframeRef.current
    try {
      const iframeDoc = iframe.contentDocument || iframe.contentWindow?.document
      if (iframeDoc) {
        // 搜索文本内容
        const textToFind = chunk.text_content.substring(0, 50)
        const walker = document.createTreeWalker(
          iframeDoc.body,
          NodeFilter.SHOW_TEXT,
          null
        )
        
        let node
        while (node = walker.nextNode()) {
          if (node.textContent?.includes(textToFind)) {
            node.parentElement?.scrollIntoView({ behavior: 'smooth', block: 'center' })
            break
          }
        }
      }
    } catch (e) {
      console.warn('无法访问 iframe 内容（可能跨域）:', e)
    }
  }

  // 解析总结中的引用标记
  const parseSummary = (summary: string) => {
    const parts = []
    const refRegex = /\[Ref: ([^\]]+)\]/g
    let lastIndex = 0
    let match

    while ((match = refRegex.exec(summary)) !== null) {
      // 添加引用标记前的文本
      if (match.index > lastIndex) {
        parts.push({
          type: 'text',
          content: summary.substring(lastIndex, match.index),
        })
      }
      
      // 添加引用标记
      parts.push({
        type: 'ref',
        chunkId: match[1],
        content: `[${parts.filter(p => p.type === 'ref').length + 1}]`,
      })
      
      lastIndex = refRegex.lastIndex
    }
    
    // 添加剩余文本
    if (lastIndex < summary.length) {
      parts.push({
        type: 'text',
        content: summary.substring(lastIndex),
      })
    }
    
    return parts.length > 0 ? parts : [{ type: 'text', content: summary }]
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">加载中...</p>
        </div>
      </div>
    )
  }

  if (error || !article) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">错误: {error || '文章不存在'}</p>
          <a
            href="/"
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            返回首页
          </a>
        </div>
      </div>
    )
  }

  const summaryParts = article.ai_summary ? parseSummary(article.ai_summary) : []

  return (
    <div className="min-h-screen bg-white">
      <div className="p-8">
        <div className="mb-6 flex justify-end">
          <ExportButton articleId={articleId} />
        </div>
        
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-start mb-4">
            <h1 className="text-3xl font-bold text-gray-900 flex-1">{article.title}</h1>
            <a
              href={article.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="ml-4 px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 whitespace-nowrap flex items-center gap-2"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
              打开原链接
            </a>
          </div>
          <div className="flex items-center text-sm text-gray-500 mb-4">
            {article.domain && <span className="mr-4">{article.domain}</span>}
            {article.publish_date && (
              <span>{format(new Date(article.publish_date), 'yyyy年MM月dd日', { locale: zhCN })}</span>
            )}
            {article.author && <span className="ml-4">作者: {article.author}</span>}
          </div>
        </div>

        {/* Split Screen 布局 */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* 左侧：AI 总结 */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-semibold">AI 分析总结</h2>
              {!article.ai_summary && (
                <button
                  onClick={handleRefresh}
                  disabled={isRefreshing}
                  className="px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded hover:bg-gray-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  <svg 
                    className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} 
                    fill="none" 
                    stroke="currentColor" 
                    viewBox="0 0 24 24"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                  {isRefreshing ? '刷新中...' : '刷新'}
                </button>
              )}
            </div>
            
            {article.ai_summary ? (
              <div className="prose max-w-none">
                {summaryParts.map((part, index) => {
                  if (part.type === 'ref' && part.chunkId) {
                    return (
                      <button
                        key={index}
                        onClick={() => handleRefClick(part.chunkId!)}
                        className="text-blue-600 hover:text-blue-800 underline font-semibold"
                      >
                        {part.content}
                      </button>
                    )
                  }
                  return <span key={index}>{part.content}</span>
                })}
              </div>
            ) : (
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-gray-500">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                  <span>总结生成中...</span>
                </div>
                {isPolling && (
                  <p className="text-xs text-gray-400">
                    正在自动检查处理状态（每 5 秒刷新一次）
                  </p>
                )}
                <p className="text-sm text-gray-500 mt-4">
                  AI 正在分析文章内容并生成总结，这可能需要几分钟时间。您可以点击上方的"刷新"按钮手动检查状态。
                </p>
              </div>
            )}
            
            {/* 图表列表 */}
            {article.chart_assets.length > 0 && (
              <div className="mt-8">
                <h3 className="text-xl font-semibold mb-4">相关图表</h3>
                <div className="space-y-4">
                  {article.chart_assets.map((chart) => (
                    <div key={chart.id} className="border rounded p-4">
                      {chart.description && (
                        <p className="text-sm text-gray-700 mb-2">{chart.description}</p>
                      )}
                      {chart.tags && chart.tags.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {chart.tags.map((tag, idx) => (
                            <span
                              key={idx}
                              className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* 右侧：HTML 快照 */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold mb-4">原始页面</h2>
            {htmlUrl ? (
              <iframe
                ref={iframeRef}
                src={htmlUrl}
                className="w-full h-[800px] border rounded"
                title="原始页面快照"
              />
            ) : (
              <p className="text-gray-500">加载中...</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

