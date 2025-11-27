import axios from 'axios';
import { Project, DesignMetadata, GeneratedDocument, CreateProjectRequest } from '@/types';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const projectApi = {
  create: (data: CreateProjectRequest): Promise<Project> =>
    api.post('/projects/', data).then(res => res.data),
  
  getStatus: (id: string): Promise<Project> =>
    api.get(`/projects/${id}/status`).then(res => res.data),
  
  download: (id: string): Promise<Blob> =>
    api.get(`/projects/${id}/download`, { responseType: 'blob' }).then(res => res.data),
};

export const figmaApi = {
  parse: (projectId: string): Promise<{ message: string; project_id: string }> =>
    api.post(`/figma/parse/${projectId}`).then(res => res.data),
  
  getMetadata: (projectId: string): Promise<DesignMetadata> =>
    api.get(`/figma/${projectId}/metadata`).then(res => res.data),
};

export const generateApi = {
  flow: (projectId: string): Promise<{ message: string; project_id: string }> =>
    api.post(`/generate/flow/${projectId}`).then(res => res.data),
  
  pdf: (projectId: string): Promise<{ message: string; project_id: string }> =>
    api.post(`/generate/pdf/${projectId}`).then(res => res.data),
  
  getDocument: (projectId: string): Promise<GeneratedDocument> =>
    api.get(`/generate/${projectId}/document`).then(res => res.data),
};