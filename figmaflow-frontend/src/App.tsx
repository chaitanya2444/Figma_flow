import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import EliteDashboard from './components/EliteDashboard'

function Landing() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-6xl font-bold text-white mb-6">FigmaFlow</h1>
        <p className="text-2xl text-white/90 mb-8">Turn Figma into Full Projects in 60 Seconds</p>
        <a href="/new" className="inline-block bg-white text-indigo-600 px-8 py-4 rounded-lg text-xl font-semibold hover:bg-gray-100">
          Start
        </a>
      </div>
    </div>
  )
}

function CreateProject() {
  const handleSubmit = async (e) => {
    e.preventDefault()
    const formData = new FormData(e.target)
    const figmaLink = formData.get('figma_link')
    const projectName = formData.get('project_name') || 'Untitled Project'
    
    if (!figmaLink) {
      alert('Please enter a Figma URL')
      return
    }
    
    try {
      // Create user
      const userResponse = await fetch('http://localhost:8000/api/v1/users/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: 'Demo User',
          email: `user${Date.now()}@example.com`
        })
      })
      const user = await userResponse.json()
      
      // Create project
      const projectResponse = await fetch('http://localhost:8000/api/v1/projects/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: user.id,
          figma_link: figmaLink,
          project_name: projectName
        })
      })
      const project = await projectResponse.json()
      
      // Redirect to project page
      window.location.href = `/project/${project.id}`
    } catch (error) {
      alert('Failed to create project')
    }
  }
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700 flex items-center justify-center">
      <div className="bg-white/10 backdrop-blur border-white/20 rounded-lg p-8 max-w-md w-full">
        <h2 className="text-white text-2xl mb-6 text-center">Create New Project</h2>
        <form onSubmit={handleSubmit}>
          <input 
            name="figma_link"
            type="text" 
            placeholder="Paste any Figma link here..." 
            className="w-full p-3 rounded mb-4 bg-white/20 border-white/30 text-white placeholder:text-white/60"
            required
          />
          <input 
            name="project_name"
            type="text" 
            placeholder="Project name (optional)" 
            className="w-full p-3 rounded mb-4 bg-white/20 border-white/30 text-white placeholder:text-white/60"
          />
          <button 
            type="submit" 
            className="w-full bg-white text-indigo-600 p-3 rounded font-semibold hover:bg-gray-100"
          >
            Start
          </button>
        </form>
        <a href="/" className="block text-center text-white/80 mt-4 hover:text-white">Back to Home</a>
      </div>
    </div>
  )
}

function ProjectDetail() {
  const projectId = window.location.pathname.split('/').pop()
  const [project, setProject] = React.useState(null)
  const [status, setStatus] = React.useState('Loading...')
  
  React.useEffect(() => {
    const fetchProject = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/projects/${projectId}/status`)
        const projectData = await response.json()
        setProject(projectData)
        setStatus(projectData.status)
        
        // Auto-trigger workflow if pending
        if (projectData.status === 'pending') {
          // Start Figma parsing
          await fetch(`http://localhost:8000/api/v1/figma/parse/${projectId}`, { method: 'POST' })
          setStatus('processing')
          
          // Wait and then generate flow and PDF
          setTimeout(async () => {
            await fetch(`http://localhost:8000/api/v1/generate/flow/${projectId}`, { method: 'POST' })
            await fetch(`http://localhost:8000/api/v1/generate/pdf/${projectId}`, { method: 'POST' })
            setStatus('completed')
          }, 3000)
        }
      } catch (error) {
        setStatus('failed')
      }
    }
    
    fetchProject()
  }, [projectId])
  
  const downloadPDF = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/projects/${projectId}/download`)
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${project?.project_name || 'project'}.pdf`
      a.click()
    } catch (error) {
      alert('Failed to download PDF')
    }
  }
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white/10 backdrop-blur border-white/20 rounded-lg p-6 mb-6">
          <h1 className="text-white text-3xl mb-4">{project?.project_name || 'Project'}</h1>
          <p className="text-white text-lg mb-4">Status: <span className="font-bold">{status.toUpperCase()}</span></p>
          <p className="text-white mb-4">Figma: {project?.figma_link}</p>
          
          {status === 'processing' && (
            <div className="text-white mb-4">
              <div className="animate-spin inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full mr-2"></div>
              Processing your Figma design and generating SDLC documentation...
            </div>
          )}
          
          {status === 'completed' && (
            <div className="mb-4">
              <p className="text-green-300 mb-4">✅ SDLC documentation generated successfully!</p>
              <button 
                onClick={downloadPDF}
                className="bg-white text-indigo-600 px-6 py-3 rounded font-semibold hover:bg-gray-100 mr-4"
              >
                📄 Download PDF
              </button>
            </div>
          )}
          
          <a href="/" className="inline-block bg-white/20 text-white px-6 py-2 rounded hover:bg-white/30">
            ← Back to Home
          </a>
        </div>
      </div>
    </div>
  )
}

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<EliteDashboard />} />
        <Route path="/landing" element={<Landing />} />
        <Route path="/new" element={<CreateProject />} />
        <Route path="/project/:id" element={<ProjectDetail />} />
      </Routes>
    </Router>
  )
}

export default App