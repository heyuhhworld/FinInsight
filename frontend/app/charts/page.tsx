/**
 * 图表墙页面
 */
'use client'

import { useState, useEffect } from 'react'
import { searchCharts, getChartImageUrl, type ChartAsset } from '@/lib/api'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'

export default function ChartsPage() {
  const [charts, setCharts] = useState<ChartAsset[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [query, setQuery] = useState('')
  const [searchInput, setSearchInput] = useState('')

  const loadCharts = async () => {
    try {
      setLoading(true)
      const data = await searchCharts(query || undefined)
      // 加载图片 URL
      const chartsWithUrls = await Promise.all(
        data.charts.map(async (chart: ChartAsset) => {
          try {
            const imageUrl = await getChartImageUrl(chart.id)
            return { ...chart, imageUrl }
          } catch {
            return chart
          }
        })
      )
      setCharts(chartsWithUrls)
    } catch (err: any) {
      setError(err.message || '加载失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCharts()
  }, [query])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    setQuery(searchInput)
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">错误: {error}</p>
          <button
            onClick={loadCharts}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            重试
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-white">
      <div className="p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">图表图库</h1>
        
        {/* 搜索框 */}
        <form onSubmit={handleSearch} className="mb-6">
          <div className="flex gap-2">
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="搜索图表（如：IRR、Valuation）..."
              className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              type="submit"
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              搜索
            </button>
          </div>
        </form>

        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">加载中...</p>
          </div>
        ) : charts.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            暂无图表
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {charts.map((chart) => (
              <div key={chart.id} className="bg-white rounded-lg shadow-md overflow-hidden">
                {(chart as any).imageUrl ? (
                  <img
                    src={(chart as any).imageUrl}
                    alt={chart.description || '图表'}
                    className="w-full h-48 object-cover"
                  />
                ) : (
                  <div className="w-full h-48 bg-gray-200 flex items-center justify-center">
                    <span className="text-gray-400">图片加载中...</span>
                  </div>
                )}
                
                <div className="p-4">
                  {chart.description && (
                    <p className="text-sm text-gray-700 mb-2 line-clamp-2">
                      {chart.description}
                    </p>
                  )}
                  
                  {chart.tags && chart.tags.length > 0 && (
                    <div className="flex flex-wrap gap-2 mb-2">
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
                  
                  <p className="text-xs text-gray-500">
                    {format(new Date(chart.created_at), 'yyyy-MM-dd', { locale: zhCN })}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

