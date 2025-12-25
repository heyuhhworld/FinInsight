'use client'

/**
 * 手动导入页面
 * 支持上传 JSON 文件或直接粘贴 JSON 数据
 */
import { useState } from 'react'
import { importJsonFile, importJsonData } from '@/lib/api'

export default function ImportPage() {
  const [importMethod, setImportMethod] = useState<'file' | 'json'>('file')
  const [file, setFile] = useState<File | null>(null)
  const [jsonText, setJsonText] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<{ success: boolean; message: string; articleId?: string } | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      if (!selectedFile.name.endsWith('.json')) {
        setError('只支持 JSON 文件格式')
        return
      }
      setFile(selectedFile)
      setError(null)
    }
  }

  const handleFileUpload = async () => {
    if (!file) {
      setError('请选择文件')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await importJsonFile(file)
      setResult({
        success: true,
        message: response.message || '导入成功',
        articleId: response.article_id,
      })
      setFile(null)
      // 重置文件输入
      const fileInput = document.getElementById('file-input') as HTMLInputElement
      if (fileInput) fileInput.value = ''
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '导入失败')
    } finally {
      setLoading(false)
    }
  }

  const handleJsonSubmit = async () => {
    if (!jsonText.trim()) {
      setError('请输入 JSON 数据')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const jsonData = JSON.parse(jsonText)
      const response = await importJsonData(jsonData)
      setResult({
        success: true,
        message: response.message || '导入成功',
        articleId: response.article_id,
      })
      setJsonText('')
    } catch (err: any) {
      if (err instanceof SyntaxError) {
        setError(`JSON 格式错误: ${err.message}`)
      } else {
        setError(err.response?.data?.detail || err.message || '导入失败')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-white">
      <div className="p-8 max-w-4xl">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            手动导入数据
          </h1>
          <p className="text-gray-600">
            通过上传 JSON 文件或直接粘贴 JSON 数据来导入文章
          </p>
        </div>

        {/* 导入方式选择 */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex gap-4 mb-6">
            <button
              onClick={() => {
                setImportMethod('file')
                setError(null)
                setResult(null)
              }}
              className={`px-4 py-2 rounded ${
                importMethod === 'file'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              上传文件
            </button>
            <button
              onClick={() => {
                setImportMethod('json')
                setError(null)
                setResult(null)
              }}
              className={`px-4 py-2 rounded ${
                importMethod === 'json'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              粘贴 JSON
            </button>
          </div>

          {/* 文件上传方式 */}
          {importMethod === 'file' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                选择 JSON 文件
              </label>
              <input
                id="file-input"
                type="file"
                accept=".json"
                onChange={handleFileChange}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 mb-4"
              />
              {file && (
                <div className="mb-4 p-3 bg-gray-50 rounded">
                  <p className="text-sm text-gray-700">
                    已选择: <span className="font-medium">{file.name}</span>
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    大小: {(file.size / 1024).toFixed(2)} KB
                  </p>
                </div>
              )}
              <button
                onClick={handleFileUpload}
                disabled={loading || !file}
                className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {loading ? '导入中...' : '上传并导入'}
              </button>
            </div>
          )}

          {/* JSON 粘贴方式 */}
          {importMethod === 'json' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                粘贴 JSON 数据
              </label>
              <textarea
                value={jsonText}
                onChange={(e) => setJsonText(e.target.value)}
                placeholder='{"user_id": "user123", "source_url": "https://example.com", "title": "文章标题", "domain": "example.com", "html_snapshot": "<html>...</html>", "captured_at": "2024-01-01T00:00:00Z", "assets": [], "extracted_images": []}'
                className="w-full h-64 p-3 border border-gray-300 rounded-md font-mono text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <div className="mt-4">
                <button
                  onClick={handleJsonSubmit}
                  disabled={loading || !jsonText.trim()}
                  className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                >
                  {loading ? '导入中...' : '导入数据'}
                </button>
              </div>
            </div>
          )}
        </div>

        {/* 错误提示 */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
            <p className="font-medium">错误</p>
            <p className="text-sm mt-1">{error}</p>
          </div>
        )}

        {/* 成功提示 */}
        {result && result.success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded mb-6">
            <p className="font-medium">导入成功！</p>
            <p className="text-sm mt-1">{result.message}</p>
            {result.articleId && (
              <p className="text-sm mt-2">
                文章 ID: <span className="font-mono">{result.articleId}</span>
              </p>
            )}
            <p className="text-xs mt-2 text-green-600">
              文章正在后台处理中，请稍后查看结果。
            </p>
            {result.articleId && (
              <a
                href={`/articles/${result.articleId}`}
                className="text-sm text-green-800 underline mt-2 inline-block"
              >
                查看文章详情 →
              </a>
            )}
          </div>
        )}

        {/* JSON 格式说明 */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-blue-900 mb-3">
            JSON 数据格式说明
          </h2>
          <div className="text-sm text-blue-800 space-y-2">
            <p>
              JSON 文件应包含以下字段（与插件导出的格式一致）：
            </p>
            <ul className="list-disc list-inside ml-4 space-y-1">
              <li><code className="bg-blue-100 px-1 rounded">user_id</code> - 用户 ID（必需）</li>
              <li><code className="bg-blue-100 px-1 rounded">source_url</code> - 源 URL（必需）</li>
              <li><code className="bg-blue-100 px-1 rounded">title</code> - 文章标题（必需）</li>
              <li><code className="bg-blue-100 px-1 rounded">domain</code> - 域名（必需）</li>
              <li><code className="bg-blue-100 px-1 rounded">html_snapshot</code> - HTML 快照（必需）</li>
              <li><code className="bg-blue-100 px-1 rounded">captured_at</code> - 捕获时间（ISO 格式）</li>
              <li><code className="bg-blue-100 px-1 rounded">assets</code> - 资源列表（可选）</li>
              <li><code className="bg-blue-100 px-1 rounded">extracted_images</code> - 提取的图片列表（可选）</li>
            </ul>
          </div>
        </div>
      </div>
    </main>
  )
}

