import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { toast } from 'sonner'
import { getProjectStatus, parseFigma, generateFlow, generatePDF, downloadPDF } from '../lib/api'
import { Button } from '../components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card'
import { Progress } from '../components/ui/progress'
import { CheckCircle, Clock, AlertCircle, Download } from 'lucide-react'

export default function ProjectPage() {
  const { id } = useParams<{ id: string }>()
  const [currentStep, setCurrentStep] = useState(0)

  const { data: project, refetch } = useQuery({
    queryKey: ['project', id],
    queryFn: () => getProjectStatus(id!),
    refetchInterval: 2000,
    enabled: !!id
  })

  const parseFigmaMutation = useMutation({
    mutationFn: () => parseFigma(id!),
    onSuccess: () => {
      setCurrentStep(1)
      toast.success('Figma parsing started!')
    }
  })

  const generateFlowMutation = useMutation({
    mutationFn: () => generateFlow(id!),
    onSuccess: () => {
      setCurrentStep(2)
      toast.success('Flow generation started!')
    }
  })

  const generatePDFMutation = useMutation({
    mutationFn: () => generatePDF(id!),
    onSuccess: () => {
      setCurrentStep(3)
      toast.success('PDF generation started!')
    }
  })

  const downloadMutation = useMutation({
    mutationFn: () => downloadPDF(id!),
    onSuccess: (blob) => {
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${project?.project_name || 'project'}-sdlc.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      toast.success('PDF downloaded!')
    }
  })

  useEffect(() => {
    if (project?.status === 'pending' && currentStep === 0) {
      parseFigmaMutation.mutate()
    }
  }, [project])

  const steps = [
    { name: 'Parse Figma', status: currentStep > 0 ? 'completed' : currentStep === 0 ? 'current' : 'pending' },
    { name: 'Generate Flow', status: currentStep > 1 ? 'completed' : currentStep === 1 ? 'current' : 'pending' },
    { name: 'Create PDF', status: currentStep > 2 ? 'completed' : currentStep === 2 ? 'current' : 'pending' },
    { name: 'Download', status: currentStep > 3 ? 'completed' : currentStep === 3 ? 'current' : 'pending' }
  ]

  const getStepIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'current': return <Clock className="w-5 h-5 text-blue-500" />
      default: return <AlertCircle className="w-5 h-5 text-gray-400" />
    }
  }

  const progress = (currentStep / 4) * 100

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              🎨 {project?.project_name}
            </CardTitle>
            <CardDescription>
              Status: {project?.status} | Figma: {project?.figma_link}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div>
                <div className="flex justify-between text-sm text-gray-600 mb-2">
                  <span>Progress</span>
                  <span>{Math.round(progress)}%</span>
                </div>
                <Progress value={progress} className="w-full" />
              </div>

              <div className="space-y-4">
                {steps.map((step, index) => (
                  <div key={step.name} className="flex items-center gap-3">
                    {getStepIcon(step.status)}
                    <span className={`font-medium ${
                      step.status === 'completed' ? 'text-green-700' :
                      step.status === 'current' ? 'text-blue-700' : 'text-gray-500'
                    }`}>
                      {step.name}
                    </span>
                  </div>
                ))}
              </div>

              <div className="flex gap-4">
                {currentStep === 1 && (
                  <Button 
                    onClick={() => generateFlowMutation.mutate()}
                    disabled={generateFlowMutation.isPending}
                  >
                    {generateFlowMutation.isPending ? 'Generating...' : 'Generate Flow'}
                  </Button>
                )}
                
                {currentStep === 2 && (
                  <Button 
                    onClick={() => generatePDFMutation.mutate()}
                    disabled={generatePDFMutation.isPending}
                  >
                    {generatePDFMutation.isPending ? 'Creating PDF...' : 'Create PDF'}
                  </Button>
                )}
                
                {project?.status === 'completed' && (
                  <Button 
                    onClick={() => downloadMutation.mutate()}
                    disabled={downloadMutation.isPending}
                    className="flex items-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    {downloadMutation.isPending ? 'Downloading...' : 'Download PDF'}
                  </Button>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}