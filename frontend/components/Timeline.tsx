/**
 * 时间轴组件
 */
'use client'

import { useState, useEffect } from 'react'
import ArticleCard from './ArticleCard'
import type { Article } from '@/lib/api'
import { getArticles } from '@/lib/api'

interface TimelineProps {
  userId?: string
}

export default function Timeline({ userId }: TimelineProps) {
  const [articles, setArticles] = useState<Article[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [hasMore, setHasMore] = useState(true)
  const [offset, setOffset] = useState(0)

  const loadArticles = async () => {
    try {
      setLoading(true)
      const data = await getArticles(userId, 20, offset)
      if (data.length === 0) {
        setHasMore(false)
      } else {
        setArticles(prev => [...prev, ...data])
        setOffset(prev => prev + data.length)
      }
    } catch (err: any) {
      console.error('加载文章失败:', err)
      if (err.code === 'ECONNREFUSED' || err.message?.includes('Network Error')) {
        setError('无法连接到后端服务。请确保后端服务正在运行 (http://localhost:8000)')
      } else {
        setError(err.response?.data?.detail || err.message || '加载失败')
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadArticles()
  }, [])

  if (error) {
    return (
      <div className="text-center py-8">
        <p className="text-red-600">错误: {error}</p>
        <button
          onClick={loadArticles}
          className="mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          重试
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-0">
      {articles.length === 0 && !loading ? (
        <div className="text-center py-12 text-gray-500">
          暂无文章
        </div>
      ) : (
        <>
          {articles.map((article) => (
            <ArticleCard key={article.id} article={article} />
          ))}
          
          {hasMore && (
            <div className="text-center py-8">
              <button
                onClick={loadArticles}
                disabled={loading}
                className="px-6 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 disabled:opacity-50 transition-colors"
              >
                {loading ? '加载中...' : '加载更多'}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}

