/**
 * API 客户端
 */
import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10秒超时
})

// 添加响应拦截器，更好地处理错误
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.code === 'ECONNREFUSED' || error.message.includes('Network Error')) {
      console.error('无法连接到后端服务，请确保后端服务正在运行:', API_BASE_URL)
    }
    return Promise.reject(error)
  }
)

export interface Article {
  id: string
  title: string
  source_url: string
  domain: string | null
  publish_date: string | null
  author: string | null
  ai_summary: string | null
  content_text: string | null
  origin_source: string | null
  created_at: string
  chart_count: number
}

export interface ArticleDetail extends Article {
  content_text: string | null
  snapshot_html_path: string
  snapshot_pdf_path: string | null
  origin_source: string
  user_id: string
  captured_at: string
  updated_at: string
  chart_assets: ChartAsset[]
  chunks: Chunk[]
}

export interface ChartAsset {
  id: string
  article_id: string
  image_path: string
  description: string | null
  metadata_json: any
  tags: string[] | null
  src_url: string | null
  width: number | null
  height: number | null
  created_at: string
}

export interface Chunk {
  id: string
  article_id: string
  text_content: string
  sequence_index: number
  created_at: string
}

/**
 * 获取文章列表
 */
export async function getArticles(userId?: string, limit = 20, offset = 0): Promise<Article[]> {
  const params: any = { limit, offset }
  if (userId) {
    params.user_id = userId
  }
  
  const response = await apiClient.get('/api/articles', { params })
  return response.data
}

/**
 * 获取文章详情
 */
export async function getArticle(articleId: string): Promise<ArticleDetail> {
  const response = await apiClient.get(`/api/articles/${articleId}`)
  return response.data
}

/**
 * 获取文章 HTML 快照 URL
 */
export async function getArticleHtmlUrl(articleId: string): Promise<string> {
  const response = await apiClient.get(`/api/articles/${articleId}/html-url`)
  return response.data.url
}

/**
 * 搜索图表
 */
export async function searchCharts(query?: string, tags?: string[], limit = 20, offset = 0) {
  const params: any = { limit, offset }
  if (query) {
    params.query = query
  }
  if (tags && tags.length > 0) {
    params.tags = tags.join(',')
  }
  
  const response = await apiClient.get('/api/charts', { params })
  return response.data
}

/**
 * 获取图表详情
 */
export async function getChart(chartId: string): Promise<ChartAsset> {
  const response = await apiClient.get(`/api/charts/${chartId}`)
  return response.data
}

/**
 * 获取图表图片 URL
 */
export async function getChartImageUrl(chartId: string): Promise<string> {
  const response = await apiClient.get(`/api/charts/${chartId}/image-url`)
  return response.data.url
}

/**
 * 手动导入 JSON 数据（通过 JSON body）
 */
export async function importJsonData(data: any): Promise<any> {
  const response = await apiClient.post('/api/ingest/json', data)
  return response.data
}

/**
 * 手动导入 JSON 文件（通过文件上传）
 */
export async function importJsonFile(file: File): Promise<any> {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await apiClient.post('/api/ingest/json-file', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

