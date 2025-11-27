import { useState } from 'react'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { projectApi } from '@/lib/api'
import { toast } from 'sonner'
import { isValidFigmaUrl } from '@/lib/utils'
import { ArrowLeft, Sparkles } from 'lucide-react'

export default function CreateProject() {
  const navigate = useNavigate()
  const [figmaLink, setFigmaLink] = useState('')
  const [projectName, setProjectName] = useState('')

  const createProject = useMutation({
    mutationFn: async (data: { figma_link: string; project_name?: string }) => {
      try {
        // Create a dummy user first
        const userResponse = await fetch('http://localhost:8000/api/v1/users/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: 'Demo User',
            email: `user${Date.now()}@example.com`
          })
        })
        
        if (!userResponse.ok) {
          throw new Error('Failed to create user')
        }
        
        const user = await userResponse.json()
        
        // Then create project with proper data structure
        const projectData = {
          user_id: user.id,
          figma_link: data.figma_link,
          project_name: data.project_name || 'Untitled Project'
        }
        
        return projectApi.create(projectData)
      } catch (error) {
        console.error('Error creating project:', error)
        throw error
      }
    },
    onSuccess: (project) => {
      toast.success('Project created! Starting...')
      navigate(`/project/${project.id}`)
    },
    onError: (error) => {
      console.error('Project creation failed:', error)
      toast.error('Failed to create project')
    }
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!figmaLink.trim()) {
      toast.error('Please enter a Figma URL')
      return
    }

    console.log('Submitting project:', { figmaLink: figmaLink.trim(), projectName: projectName.trim() })
    
    createProject.mutate({
      figma_link: figmaLink.trim(),
      project_name: projectName.trim() || undefined
    })
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <Button 
          variant="ghost" 
          className="text-white mb-6"
          onClick={() => navigate('/')}
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back
        </Button>

        <Card className="bg-white/10 backdrop-blur border-white/20">
          <CardHeader>
            <CardTitle className="text-white text-center">Create New Project</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <Input
                  placeholder="Paste any Figma link here..."
                  value={figmaLink}
                  onChange={(e) => setFigmaLink(e.target.value)}
                  className="bg-white/20 border-white/30 text-white placeholder:text-white/60"
                  required
                />
              </div>
              
              <div>
                <Input
                  placeholder="Project name (optional)"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  className="bg-white/20 border-white/30 text-white placeholder:text-white/60"
                />
              </div>

              <Button 
                type="submit" 
                className="w-full bg-white text-indigo-600 hover:bg-gray-100"
                disabled={createProject.isPending}
              >
                <Sparkles className="mr-2 h-4 w-4" />
                {createProject.isPending ? 'Creating...' : 'Start'}
              </Button>
            </form>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}