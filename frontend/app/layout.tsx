import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'FinInsight - 金融资讯情报平台',
  description: '私募股权（PE/VC）领域的资讯聚合与智能分析平台',
}

import Sidebar from '@/components/Sidebar'

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body>
        <div className="flex">
          <Sidebar />
          <div className="flex-1">
            {children}
          </div>
        </div>
      </body>
    </html>
  )
}

