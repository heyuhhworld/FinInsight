/**
 * Dashboard 页面 - 资讯流展示
 */
import Timeline from '@/components/Timeline'

export default function Home() {
  return (
    <main className="min-h-screen bg-white">
      <div className="p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">
          最新情报流
        </h1>
        <Timeline />
      </div>
    </main>
  )
}

