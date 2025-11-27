export interface Project {
  id: string;
  figma_link: string;
  project_name?: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  created_at: string;
  updated_at: string;
}

export interface DesignMetadata {
  id: string;
  project_id: string;
  colors: Record<string, string>;
  fonts: Record<string, string>;
  spacing: Record<string, number>;
  components: Record<string, string[]>;
  layout: Record<string, any>;
  extracted_at: string;
}

export interface GeneratedDocument {
  id: string;
  project_id: string;
  pdf_path: string;
  project_flow_text: string;
  architecture_diagram: string;
  generated_at: string;
}

export interface CreateProjectRequest {
  user_id: string;
  figma_link: string;
  project_name?: string;
}