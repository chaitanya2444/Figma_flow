import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface Project {
  id: string;
  project_name: string;
  status: string;
}

interface Progress {
  percentage: number;
  status: string;
  current_step: number;
  total_steps: number;
}

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

const EliteDashboard: React.FC = () => {
  const [currentProject, setCurrentProject] = useState<string | null>(null);
  const [progress, setProgress] = useState<Progress>({} as Progress);
  const [isGenerating, setIsGenerating] = useState(false);

  const API_BASE = 'http://localhost:8000/api/v1';

  const waitForProjectStatus = async (
    projectId: string,
    desiredStatus: Project['status'] = 'completed',
    timeoutMs = 120000,
    intervalMs = 2000
  ) => {
    const startedAt = Date.now();
    while (Date.now() - startedAt < timeoutMs) {
      const response = await axios.get<Project>(`${API_BASE}/projects/${projectId}/status`);
      const status = response.data.status;

      if (status === desiredStatus) {
        return;
      }

      if (status === 'failed') {
        throw new Error('Figma parsing failed—check backend logs');
      }

      await sleep(intervalMs);
    }

    throw new Error('Timed out waiting for project parse completion');
  };

  const createProject = async (figmaUrl: string, projectName: string) => {
    try {
      setIsGenerating(true);
      setProgress({ percentage: 0, current_step: 0, total_steps: 5, status: 'Initializing...' });
      
      const userResponse = await axios.post(`${API_BASE}/users/`, {
        name: 'Elite User',
        email: `user${Date.now()}@elite.dev`
      });
      
      const projectResponse = await axios.post(`${API_BASE}/projects/`, {
        user_id: userResponse.data.id,
        figma_link: figmaUrl,
        project_name: projectName
      });
      
      const projectId = projectResponse.data.id;
      setCurrentProject(projectId);

      setProgress({ percentage: 5, current_step: 1, total_steps: 5, status: 'Parsing Figma design...' });
      await axios.post(`${API_BASE}/figma/parse/${projectId}`);
      await waitForProjectStatus(projectId);

      setProgress({ percentage: 15, current_step: 2, total_steps: 5, status: 'Generating SDLC flow...' });
      await axios.post(`${API_BASE}/generate/flow/${projectId}`);

      setProgress({ percentage: 25, current_step: 3, total_steps: 5, status: 'Starting PDF generation...' });
      await axios.post(`${API_BASE}/generate/pdf/${projectId}`);
      
      trackProgress(projectId);
      
    } catch (error) {
      console.error('Generation failed:', error);
      setIsGenerating(false);
    }
  };

  const trackProgress = (projectId: string) => {
    const interval = setInterval(async () => {
      try {
        const response = await axios.get(`${API_BASE}/generate/${projectId}/progress`);
        const progressData = response.data;
        
        setProgress(progressData);
        
        if (progressData.percentage >= 100) {
          clearInterval(interval);
          setIsGenerating(false);
        }
      } catch (error) {
        console.error('Progress tracking failed:', error);
      }
    }, 500);
  };

  const downloadPDF = async (projectId: string) => {
    try {
      const response = await axios.get(`${API_BASE}/projects/${projectId}/download`, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `elite-architecture-${projectId.slice(0, 8)}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      console.error('Download failed:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="container mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mb-4">
            Elite Architecture Generator
          </h1>
          <p className="text-gray-300 text-lg">
            AI-powered system architecture generation from Figma designs by Senior Elite Master Developer
          </p>
        </div>

        <div className="bg-white/10 backdrop-blur-lg rounded-2xl border border-white/20 p-8 mb-8">
          <h2 className="text-2xl font-semibold text-white mb-6">Generate Architecture</h2>
          <form onSubmit={(e) => {
            e.preventDefault();
            const formData = new FormData(e.target as HTMLFormElement);
            createProject(
              formData.get('figmaUrl') as string, 
              formData.get('projectName') as string
            );
          }}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <input
                name="figmaUrl"
                type="url"
                placeholder="Figma URL (e.g., https://www.figma.com/file/...)"
                className="px-4 py-4 bg-white/10 border border-white/30 rounded-xl text-white placeholder-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent backdrop-blur-sm"
                required
              />
              <input
                name="projectName"
                type="text"
                placeholder="Project Name"
                className="px-4 py-4 bg-white/10 border border-white/30 rounded-xl text-white placeholder-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent backdrop-blur-sm"
                required
              />
            </div>
            <button
              type="submit"
              disabled={isGenerating}
              className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-600 text-white px-8 py-4 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 disabled:scale-100"
            >
              {isGenerating ? 'Generating Elite Architecture...' : 'Generate Architecture'}
            </button>
          </form>
        </div>

        {isGenerating && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl border border-white/20 p-8 mb-8">
            <h3 className="text-xl font-semibold text-white mb-6">Elite Generation Progress</h3>
            <div className="mb-6">
              <div className="flex justify-between text-sm text-gray-300 mb-3">
                <span>{progress.status || 'Initializing elite systems...'}</span>
                <span className="font-mono">{progress.percentage || 0}%</span>
              </div>
              <div className="w-full bg-gray-700/50 rounded-full h-4 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 h-4 rounded-full transition-all duration-500 relative"
                  style={{ width: `${progress.percentage || 0}%` }}
                >
                  <div className="absolute inset-0 bg-white/20 animate-pulse"></div>
                </div>
              </div>
              <div className="text-xs text-gray-400 mt-2">
                Step {progress.current_step || 0} of {progress.total_steps || 5}
              </div>
            </div>
          </div>
        )}

        <div className="bg-white/10 backdrop-blur-lg rounded-2xl border border-white/20 p-8 mb-8">
          <h3 className="text-xl font-semibold text-white mb-6">Elite Templates</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                name: 'Healthcare Dashboard',
                url: 'https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard',
                type: 'Complex Dashboard',
                icon: '🏥'
              },
              {
                name: 'E-commerce Mobile',
                url: 'https://www.figma.com/community/file/1234567890/ecommerce-mobile',
                type: 'Mobile Application',
                icon: '📱'
              },
              {
                name: 'SaaS Analytics',
                url: 'https://www.figma.com/community/file/9876543210/analytics-dashboard',
                type: 'Analytics Platform',
                icon: '📊'
              }
            ].map((template, index) => (
              <div key={index} className="bg-white/5 border border-white/10 rounded-xl p-6 hover:bg-white/10 transition-all duration-300 transform hover:scale-105">
                <div className="text-3xl mb-3">{template.icon}</div>
                <h4 className="font-semibold text-white mb-2">{template.name}</h4>
                <p className="text-sm text-gray-300 mb-4">{template.type}</p>
                <button
                  onClick={() => createProject(template.url, template.name)}
                  disabled={isGenerating}
                  className="w-full bg-white/10 hover:bg-white/20 disabled:bg-gray-600/50 text-white py-3 px-4 rounded-lg font-medium transition-all duration-300"
                >
                  Generate Elite Architecture
                </button>
              </div>
            ))}
          </div>
        </div>

        {currentProject && !isGenerating && (
          <div className="bg-gradient-to-r from-green-600/20 to-blue-600/20 backdrop-blur-lg rounded-2xl border border-green-400/30 p-8">
            <h3 className="text-xl font-semibold text-white mb-4">Elite Architecture Ready</h3>
            <p className="text-gray-300 mb-6">Your professional system architecture has been generated by our elite AI system.</p>
            <button
              onClick={() => downloadPDF(currentProject)}
              className="bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700 text-white px-8 py-4 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105"
            >
              Download Elite Architecture PDF
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default EliteDashboard;