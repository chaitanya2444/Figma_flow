import { useParams } from 'react-router-dom'

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>()

  return (
    <div className="min-h-screen bg-blue-600 p-8">
      <div className="text-white text-2xl">
        Project Detail Page
      </div>
      <div className="text-white mt-4">
        Project ID: {id}
      </div>
      <div className="text-white mt-4">
        This page is working!
      </div>
    </div>
  )
}