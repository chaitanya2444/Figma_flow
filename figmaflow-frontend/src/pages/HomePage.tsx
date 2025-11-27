import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { toast } from 'sonner'
import { createUser, createProject } from '../lib/api'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Label } from '../components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card'

export default function HomePage() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    figmaLink: '',
    projectName: ''
  })

  const createProjectMutation = useMutation({
    mutationFn: async (data: typeof formData) => {
      const user = await createUser({ name: data.name, email: data.email })
      const project = await createProject({
        user_id: user.id,
        figma_link: data.figmaLink,
        project_name: data.projectName
      })
      return project
    },
    onSuccess: (project) => {
      toast.success('Project created successfully!')
      navigate(`/project/${project.id}`)
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create project')
    }
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!formData.name || !formData.email || !formData.figmaLink || !formData.projectName) {
      toast.error('Please fill in all fields')
      return
    }
    createProjectMutation.mutate(formData)
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-2xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            🎨 FigmaFlow
          </h1>
          <p className="text-xl text-gray-600">
            Transform your Figma designs into complete SDLC documentation
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Create New Project</CardTitle>
            <CardDescription>
              Enter your details and Figma link to generate comprehensive project documentation
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="name">Name</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                    placeholder="Your name"
                  />
                </div>
                <div>
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                    placeholder="your@email.com"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="projectName">Project Name</Label>
                <Input
                  id="projectName"
                  value={formData.projectName}
                  onChange={(e) => setFormData(prev => ({ ...prev, projectName: e.target.value }))}
                  placeholder="My Awesome Project"
                />
              </div>
              
              <div>
                <Label htmlFor="figmaLink">Figma Link</Label>
                <Input
                  id="figmaLink"
                  value={formData.figmaLink}
                  onChange={(e) => setFormData(prev => ({ ...prev, figmaLink: e.target.value }))}
                  placeholder="https://www.figma.com/file/..."
                />
              </div>

              <Button 
                type="submit" 
                className="w-full"
                disabled={createProjectMutation.isPending}
              >
                {createProjectMutation.isPending ? 'Creating...' : 'Generate SDLC Documentation'}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}