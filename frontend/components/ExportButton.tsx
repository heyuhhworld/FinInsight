/**
 * 导出按钮组件
 */
'use client'

import { useState } from 'react'

interface ExportButtonProps {
  articleId: string
}

export default function ExportButton({ articleId }: ExportButtonProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleExport = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_URL}/api/articles/${articleId}/export-pdf`)
      
      if (!response.ok) {
        throw new Error('导出失败')
      }
      
      const data = await response.json()
      
      // 打开 PDF 链接
      window.open(data.pdf_url, '_blank')
    } catch (err: any) {
      setError(err.message || '导出失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <button
        onClick={handleExport}
        disabled={loading}
        className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
      >
        {loading ? '导出中...' : '导出 PDF'}
      </button>
      {error && (
        <p className="mt-2 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}

