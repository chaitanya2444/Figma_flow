import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { useNavigate } from 'react-router-dom'
import { Zap, Figma, FileText } from 'lucide-react'

export default function Landing() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center max-w-4xl"
      >
        <motion.h1 
          className="text-6xl font-bold text-white mb-6"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2 }}
        >
          FigmaFlow
        </motion.h1>
        
        <motion.p 
          className="text-2xl text-white/90 mb-8"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
        >
          Turn Figma into Full Projects in 60 Seconds
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <Button 
            size="lg" 
            className="text-xl px-8 py-4 bg-white text-indigo-600 hover:bg-gray-100"
            onClick={() => navigate('/new')}
          >
            <Zap className="mr-2 h-6 w-6" />
            Start
          </Button>
        </motion.div>

        <motion.div 
          className="grid md:grid-cols-3 gap-6 mt-16"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
        >
          <Card className="bg-white/10 backdrop-blur border-white/20">
            <CardContent className="p-6 text-center">
              <Figma className="h-12 w-12 text-white mx-auto mb-4" />
              <h3 className="text-white font-semibold mb-2">Parse Figma</h3>
              <p className="text-white/80">Extract colors, fonts, and components</p>
            </CardContent>
          </Card>
          
          <Card className="bg-white/10 backdrop-blur border-white/20">
            <CardContent className="p-6 text-center">
              <Zap className="h-12 w-12 text-white mx-auto mb-4" />
              <h3 className="text-white font-semibold mb-2">Generate Flow</h3>
              <p className="text-white/80">AI creates complete SDLC workflow</p>
            </CardContent>
          </Card>
          
          <Card className="bg-white/10 backdrop-blur border-white/20">
            <CardContent className="p-6 text-center">
              <FileText className="h-12 w-12 text-white mx-auto mb-4" />
              <h3 className="text-white font-semibold mb-2">Download PDF</h3>
              <p className="text-white/80">Beautiful project documentation</p>
            </CardContent>
          </Card>
        </motion.div>
      </motion.div>
    </div>
  )
}