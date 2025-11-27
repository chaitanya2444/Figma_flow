"""
Figma-Style UI/UX Diagram Generator
"""
import json
from typing import Dict, Any, List, Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import ollama
except ImportError:
    ollama = None

from app.core.config import settings


class FigmaStyleGenerator:
    def __init__(self):
        self.colors = {
            "primary": "#6366F1",
            "secondary": "#8B5CF6", 
            "success": "#10B981",
            "warning": "#F59E0B",
            "error": "#EF4444",
            "neutral": "#6B7280",
            "background": "#F8FAFC",
            "surface": "#FFFFFF"
        }
        self.llm_client = self._init_llm_client()
    
    def _init_llm_client(self):
        """Initialize preferred LLM client if configured"""
        if settings.openai_api_key and OpenAI:
            return {"provider": "openai", "client": OpenAI(api_key=settings.openai_api_key)}
        if ollama:
            return {"provider": "ollama", "model": settings.ollama_model or "llama3.1"}
        return None
    
    def _generate_llm_architecture(self, project_name: str, design_data: Dict[str, Any], structure: Dict[str, Any]) -> Optional[str]:
        """Use LLM to build context-aware Mermaid diagram"""
        if not self.llm_client:
            return None
        
        try:
            summary = self._build_context_summary(project_name, design_data, structure)
            prompt = f"""
You are an elite system architect. Generate a Mermaid flowchart that models the system architecture for the following Figma project.

Project: {project_name}
Context JSON:
{json.dumps(summary, indent=2)}

Guidelines:
- Use real page and component names where provided (truncate to 30 chars if longer).
- Group nodes into logical subgraphs (Frontend, Backend, Data, Integrations, etc.).
- Highlight navigation style (sidebar/bottom tabs/web) if indicated.
- Include key realtime/auth/table capabilities if flags are true.
- Return ONLY valid Mermaid code (starting with flowchart or graph) without fencing or explanation.
"""
            provider = self.llm_client.get("provider")
            content = ""
            if provider == "openai":
                response = self.llm_client["client"].chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You output concise Mermaid diagrams representing software architectures."},
                        {"role": "user", "content": prompt.strip()}
                    ],
                    temperature=0.4,
                    max_tokens=800
                )
                content = response.choices[0].message.content.strip()
            elif provider == "ollama":
                response = ollama.chat(
                    model=self.llm_client.get("model", "llama3.1"),
                    messages=[
                        {"role": "system", "content": "You output concise Mermaid diagrams representing software architectures."},
                        {"role": "user", "content": prompt.strip()}
                    ],
                    options={"temperature": 0.3}
                )
                content = response["message"]["content"].strip()
            else:
                return None
            
            mermaid = self._extract_mermaid(content)
            if mermaid and ("flowchart" in mermaid or "graph" in mermaid):
                return mermaid
        except Exception:
            return None
        return None
    
    def _extract_mermaid(self, content: str) -> str:
        """Extract Mermaid code block"""
        if "```" in content:
            parts = content.split("```")
            for part in parts:
                stripped = part.strip()
                if stripped.startswith("mermaid"):
                    return stripped[len("mermaid"):].strip()
                if stripped.startswith("flowchart") or stripped.startswith("graph"):
                    return stripped
        return content
    
    def _build_context_summary(self, project_name: str, design_data: Dict[str, Any], structure: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare structured context for LLM consumption"""
        pages = structure.get("raw_page_names", [])[:8]
        components = structure.get("raw_component_names", [])[:20]
        component_map = structure.get("page_component_map", {})
        nav_type = structure.get("navigation_type", "web")
        
        def _trim(items: List[str], limit: int = 24) -> List[str]:
            result = []
            for item in items[:limit]:
                if isinstance(item, str):
                    result.append(item.strip()[:40])
            return result
        
        return {
            "project_name": project_name,
            "navigation": nav_type,
            "pages": _trim(pages),
            "top_components": _trim(components),
            "page_component_map": {k: _trim(v if isinstance(v, list) else [v]) for k, v in component_map.items()},
            "flags": {
                "has_auth_flow": structure.get("has_auth_flow", False),
                "has_data_tables": structure.get("has_data_tables", False),
                "has_forms": structure.get("has_forms", False),
                "has_chat_realtime": structure.get("has_chat_realtime", False)
            },
            "design_tokens": {
                "colors": list((design_data.get("colors") or {}).keys())[:6],
                "fonts": list((design_data.get("fonts") or {}).keys())[:4]
            }
        }
    
    def generate_system_architecture(self, project_name: str, design_data: Dict[str, Any]) -> str:
        """Generate unique architecture using real Figma data"""
        
        structure = design_data.get('structure') or design_data.get('layout', {}).get('structure', {})
        if not structure:
            return self._fallback_architecture(project_name)
        
        llm_architecture = self._generate_llm_architecture(project_name, design_data, structure)
        if llm_architecture:
            return llm_architecture
        
        pages = structure.get('raw_page_names') or list((design_data.get('components') or {}).keys())
        components = structure.get('raw_component_names')
        if not components:
            components = []
            for comp_values in (design_data.get('components') or {}).values():
                if isinstance(comp_values, list):
                    components.extend(comp_values)
                elif isinstance(comp_values, dict):
                    components.extend(comp_values.keys())
                elif isinstance(comp_values, str):
                    components.append(comp_values)
        
        context = {
            'pages': [p for p in pages if p],
            'components': [c for c in components if c],
            'navigation_type': structure.get('navigation_type', 'web'),
            'has_data_tables': structure.get('has_data_tables', False),
            'has_forms': structure.get('has_forms', False),
            'has_chat_realtime': structure.get('has_chat_realtime', False),
            'has_auth_flow': structure.get('has_auth_flow', False)
        }
        
        return self._generate_unique_architecture(context)
    
    def _generate_unique_architecture(self, context: Dict[str, Any]) -> str:
        """Generate 100% unique architecture using real data"""
        
        pages = context.get('pages', [])[:6]
        components = context.get('components', [])[:15]
        nav_type = context.get('navigation_type', 'web')
        
        if not pages:
            pages = ['Landing', 'Dashboard', 'Workspace', 'Settings']
        if not components:
            components = ['Header', 'Card', 'Analytics Widget', 'Form Panel']
        
        context = {
            **context,
            'pages': pages,
            'components': components
        }
        
        if nav_type == 'sidebar':
            return self._sidebar_architecture(pages, components, context)
        elif nav_type == 'bottom_tabs':
            return self._mobile_architecture(pages, components, context)
        else:
            return self._web_architecture(pages, components, context)
    
    def _sidebar_architecture(self, pages: list, components: list, context: Dict) -> str:
        """Sidebar navigation architecture"""
        
        page_nodes = '\n    '.join([f'{page.replace(" ", "_")}["`{page} Page`"]' for page in pages[:4]])
        comp_nodes = '\n    '.join([f'{comp.replace(" ", "_")}["`{comp}`"]' for comp in components[:8]])
        
        realtime_layer = """
    %% Realtime Layer
    subgraph "Realtime Services"
        SUPABASE["Supabase Realtime"]
        WEBSOCKET["WebSocket Manager"]
    end
    """ if context.get('has_chat_realtime') else ""
        
        table_layer = """
    %% Data Management
    subgraph "Data Tables"
        TANSTACK["TanStack Table"]
        SERVER_RENDER["Server-side Rendering"]
    end
    """ if context.get('has_data_tables') else ""
        
        return f"""
flowchart LR
    %% Unique Sidebar Architecture
    
    subgraph "Pages"
        {page_nodes}
    end
    
    subgraph "Components"
        {comp_nodes}
    end
    
    subgraph "Next.js App Router"
        LAYOUT["Layout Component"]
        SIDEBAR["Sidebar Navigation"]
        DYNAMIC["Dynamic Routes"]
    end
    
    {realtime_layer}
    {table_layer}
    
    %% Connections
    SIDEBAR --> {' --> '.join([p.replace(' ', '_') for p in pages[:3]])}
    LAYOUT --> SIDEBAR
    DYNAMIC --> LAYOUT
    
    classDef pages fill:#E0E7FF,stroke:#6366F1,stroke-width:2px
    classDef components fill:#F3E8FF,stroke:#8B5CF6,stroke-width:2px
    
    class {','.join([p.replace(' ', '_') for p in pages])} pages
    class {','.join([c.replace(' ', '_') for c in components[:5]])} components
"""
    
    def _mobile_architecture(self, pages: list, components: list, context: Dict) -> str:
        """Mobile bottom tabs architecture"""
        
        tab_pages = pages[:4] if pages else ['Home', 'Profile', 'Settings', 'More']
        mobile_comps = components[:6] if components else ['Button', 'Card', 'List']
        
        return f"""
flowchart TD
    %% Unique Mobile Architecture
    
    subgraph "React Native + Expo"
        EXPO["Expo Router"]
        TABS["Bottom Tab Navigator"]
        STACK["Stack Navigator"]
    end
    
    subgraph "Tab Screens"
        {' --> '.join([f'TAB_{p.replace(" ", "_")}["{p}"]' for p in tab_pages])}
    end
    
    subgraph "Mobile Components"
        {' --> '.join([f'COMP_{c.replace(" ", "_")}["{c}"]' for c in mobile_comps])}
    end
    
    EXPO --> TABS
    TABS --> TAB_{tab_pages[0].replace(' ', '_') if tab_pages else 'Home'}
    STACK --> EXPO
    
    classDef mobile fill:#FEF3C7,stroke:#F59E0B,stroke-width:2px
    classDef tabs fill:#E0E7FF,stroke:#6366F1,stroke-width:2px
    
    class EXPO,TABS,STACK mobile
    class {','.join([f'TAB_{p.replace(" ", "_")}' for p in tab_pages])} tabs
"""
    
    def _web_architecture(self, pages: list, components: list, context: Dict) -> str:
        """Standard web architecture"""
        
        web_pages = pages[:5] if pages else ['Landing', 'Dashboard', 'Profile']
        web_comps = components[:10] if components else ['Header', 'Footer', 'Card']
        
        auth_flow = """
    subgraph "Authentication"
        AUTH["Auth Provider"]
        LOGIN["Login Flow"]
        PROTECT["Protected Routes"]
    end
    """ if context.get('has_auth_flow') else ""
        
        return f"""
graph TB
    %% Unique Web Architecture
    
    subgraph "Frontend Pages"
        {' --> '.join([f'{p.replace(" ", "_")}["{p}"]' for p in web_pages])}
    end
    
    subgraph "UI Components"
        {' --> '.join([f'{c.replace(" ", "_")}["{c}"]' for c in web_comps])}
    end
    
    {auth_flow}
    
    subgraph "State Management"
        STORE["Global Store"]
        CONTEXT["React Context"]
    end
    
    STORE --> {web_pages[0].replace(' ', '_') if web_pages else 'Landing'}
    CONTEXT --> STORE
    
    classDef pages fill:#D1FAE5,stroke:#10B981,stroke-width:2px
    classDef components fill:#FEE2E2,stroke:#EF4444,stroke-width:2px
    
    class {','.join([p.replace(' ', '_') for p in web_pages])} pages
    class {','.join([c.replace(' ', '_') for c in web_comps[:5]])} components
"""
    
    def _fallback_architecture(self, project_name: str) -> str:
        """Fallback when no structure data"""
        return f"""
graph TD
    A["{project_name} Frontend"] --> B["API Gateway"]
    B --> C["Database"]
    D["Components"] --> A
"""
    
    def generate_user_flow(self, project_name: str, user_journey: Dict[str, Any]) -> str:
        """Generate Figma-style user flow diagram"""
        
        return f"""
flowchart TD
    %% Figma-style User Flow for {project_name}
    
    START(["`User Starts
    Landing Page
    First Impression`"])
    
    %% Authentication Flow
    subgraph "Authentication"
        LOGIN["`**Login/Register**
        Email + Password
        OAuth Options`"]
        
        VERIFY["`**Email Verification**
        Confirmation Link
        Account Activation`"]
    end
    
    %% Main Dashboard
    DASHBOARD["`Dashboard
    Project Overview
    Recent Activity
    Quick Actions`"]
    
    %% Project Creation Flow
    subgraph "Project Management"
        CREATE["`**Create Project**
        Project Name
        Figma Link Input`"]
        
        VALIDATE["`**Validate Figma**
        URL Verification
        Access Check`"]
        
        PARSE["`**Parse Design**
        Extract Components
        Analyze Colors/Fonts`"]
    end
    
    %% Generation Flow
    subgraph "Content Generation"
        GENERATE["`**Generate Architecture**
        System Design
        Component Mapping`"]
        
        REVIEW["`**Review & Edit**
        Customize Output
        Add Comments`"]
        
        EXPORT["`**Export PDF**
        Download Document
        Share Link`"]
    end
    
    %% Settings & Profile
    subgraph "User Management"
        PROFILE["`**User Profile**
        Personal Info
        Preferences`"]
        
        SETTINGS["`**Settings**
        Notifications
        API Keys`"]
        
        HISTORY["`**Project History**
        Past Projects
        Analytics`"]
    end
    
    %% Flow Connections
    START --> LOGIN
    LOGIN --> VERIFY
    VERIFY --> DASHBOARD
    
    DASHBOARD --> CREATE
    DASHBOARD --> PROFILE
    DASHBOARD --> HISTORY
    
    CREATE --> VALIDATE
    VALIDATE --> PARSE
    PARSE --> GENERATE
    
    GENERATE --> REVIEW
    REVIEW --> EXPORT
    EXPORT --> DASHBOARD
    
    PROFILE --> SETTINGS
    SETTINGS --> DASHBOARD
    HISTORY --> DASHBOARD
    
    %% Error Flows
    VALIDATE -.->|"Invalid URL"| CREATE
    PARSE -.->|"Parse Failed"| CREATE
    GENERATE -.->|"Retry"| PARSE
    
    %% Styling
    classDef start fill:#E0F2FE,stroke:#0891B2,stroke-width:3px,color:#0E7490
    classDef auth fill:#FDF2F8,stroke:#EC4899,stroke-width:2px,color:#BE185D
    classDef main fill:#F0FDF4,stroke:#22C55E,stroke-width:2px,color:#15803D
    classDef process fill:#FEF3C7,stroke:#F59E0B,stroke-width:2px,color:#D97706
    classDef manage fill:#F3E8FF,stroke:#8B5CF6,stroke-width:2px,color:#7C3AED
    
    class START start
    class LOGIN,VERIFY auth
    class DASHBOARD main
    class CREATE,VALIDATE,PARSE,GENERATE,REVIEW,EXPORT process
    class PROFILE,SETTINGS,HISTORY manage
"""
    
    def generate_database_schema(self, project_name: str, entities: Dict[str, Any]) -> str:
        """Generate Figma-style database schema diagram"""
        
        return f"""
erDiagram
    %% Figma-style Database Schema for {project_name}
    
    %% Core User Management
    USERS {{
        uuid id PK
        varchar name
        varchar email UK
        varchar password_hash
        timestamp created_at
        timestamp updated_at
        boolean is_active
        varchar avatar_url
    }}
    
    %% Project Management
    PROJECTS {{
        uuid id PK
        uuid user_id FK
        varchar project_name
        text figma_link
        enum status
        json metadata
        timestamp created_at
        timestamp updated_at
    }}
    
    %% Design System Data
    DESIGN_METADATA {{
        uuid id PK
        uuid project_id FK
        json colors
        json typography
        json components
        json spacing
        json layout
        timestamp extracted_at
    }}
    
    %% Generated Content
    GENERATED_DOCUMENTS {{
        uuid id PK
        uuid project_id FK
        text project_flow_text
        json architecture_diagram
        varchar pdf_path
        json generation_metadata
        timestamp generated_at
    }}
    
    %% User Sessions & Activity
    USER_SESSIONS {{
        uuid id PK
        uuid user_id FK
        varchar session_token
        json device_info
        timestamp created_at
        timestamp expires_at
        boolean is_active
    }}
    
    %% API Usage Tracking
    API_USAGE {{
        uuid id PK
        uuid user_id FK
        varchar endpoint
        varchar method
        json request_data
        json response_data
        integer status_code
        timestamp created_at
    }}
    
    %% File Management
    FILE_STORAGE {{
        uuid id PK
        uuid project_id FK
        varchar file_name
        varchar file_path
        varchar file_type
        bigint file_size
        varchar checksum
        timestamp uploaded_at
    }}
    
    %% Relationships
    USERS ||--o{{ PROJECTS : "owns"
    USERS ||--o{{ USER_SESSIONS : "has"
    USERS ||--o{{ API_USAGE : "makes"
    
    PROJECTS ||--|| DESIGN_METADATA : "contains"
    PROJECTS ||--|| GENERATED_DOCUMENTS : "produces"
    PROJECTS ||--o{{ FILE_STORAGE : "stores"
    
    %% Additional Relationships
    GENERATED_DOCUMENTS ||--o{{ FILE_STORAGE : "references"
"""
    
    def generate_component_hierarchy(self, components: Dict[str, Any]) -> str:
        """Generate Figma-style component hierarchy"""
        
        return f"""
graph TB
    %% Figma-style Component Hierarchy
    
    subgraph "Design System"
        TOKENS["`**Design Tokens**
        Colors, Typography
        Spacing, Shadows`"]
        
        ATOMS["`**Atoms**
        Button, Input
        Icon, Label`"]
        
        MOLECULES["`**Molecules**
        Form Field
        Search Box, Card`"]
        
        ORGANISMS["`**Organisms**
        Header, Sidebar
        Data Table, Form`"]
        
        TEMPLATES["`**Templates**
        Page Layouts
        Grid Systems`"]
        
        PAGES["`**Pages**
        Dashboard, Settings
        Profile, Reports`"]
    end
    
    %% Hierarchy Flow
    TOKENS --> ATOMS
    ATOMS --> MOLECULES
    MOLECULES --> ORGANISMS
    ORGANISMS --> TEMPLATES
    TEMPLATES --> PAGES
    
    %% Styling
    classDef tokens fill:#FEF3C7,stroke:#F59E0B,stroke-width:2px
    classDef atoms fill:#DBEAFE,stroke:#3B82F6,stroke-width:2px
    classDef molecules fill:#D1FAE5,stroke:#10B981,stroke-width:2px
    classDef organisms fill:#E0E7FF,stroke:#6366F1,stroke-width:2px
    classDef templates fill:#F3E8FF,stroke:#8B5CF6,stroke-width:2px
    classDef pages fill:#FEE2E2,stroke:#EF4444,stroke-width:2px
    
    class TOKENS tokens
    class ATOMS atoms
    class MOLECULES molecules
    class ORGANISMS organisms
    class TEMPLATES templates
    class PAGES pages
"""

def generate_figma_style_diagrams(project_name: str, design_data: Dict[str, Any]) -> Dict[str, str]:
    """Generate all Figma-style diagrams with KILL_REPETITION"""
    
    generator = FigmaStyleGenerator()
    
    # Only return the architecture diagram to align with user expectations
    return {
        "System Architecture": generator.generate_system_architecture(project_name, design_data)
    }