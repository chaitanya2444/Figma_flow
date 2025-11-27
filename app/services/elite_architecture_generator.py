"""
Elite Master Architecture Generator with complete system design
"""
import json
import hashlib
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logger import logger

try:
    import openai
except ImportError:
    openai = None

try:
    import ollama
except ImportError:
    ollama = None

class EliteArchitectureGenerator:
    def __init__(self):
        self.llm_providers = [
            ('ollama', self._generate_with_ollama),
            ('openai_gpt4', self._generate_with_openai_gpt4),
            ('openai_gpt35', self._generate_with_openai_gpt35)
        ]
    
    async def generate_complete_architecture(self, design_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate complete system architecture based on design analysis"""
        
        # Create architecture prompt
        prompt = self._create_architecture_prompt(design_analysis)
        
        # Get LLM-generated architecture
        for provider_name, provider_func in self.llm_providers:
            try:
                logger.info(f"Generating architecture with {provider_name}...")
                result = await provider_func(prompt)
                if result and self._validate_architecture(result):
                    logger.info(f"Successfully generated architecture with {provider_name}")
                    return self._enhance_architecture(result, design_analysis)
            except Exception as e:
                logger.warning(f"{provider_name} failed: {e}")
                continue
        
        # Fallback architecture
        logger.warning("All LLM providers failed, using elite fallback")
        return self._elite_fallback_architecture(design_analysis)
    
    def _create_architecture_prompt(self, design_analysis: Dict[str, Any]) -> str:
        """Create comprehensive architecture generation prompt"""
        
        project_name = design_analysis.get("project_name", "Unknown Project")
        design_system = design_analysis.get("design_system", {})
        components = design_analysis.get("extracted_components", {})
        colors = design_analysis.get("extracted_colors", {})
        
        return f"""
ELITE MASTER SYSTEM ARCHITECTURE GENERATION

Project: {project_name}
Design System Analysis: {json.dumps(design_system, indent=2)[:1000]}...
Components: {components}
Color Palette: {colors}

Generate COMPLETE system architecture including:

1. SYSTEM ARCHITECTURE DIAGRAMS:
   - High-level system overview (Mermaid flowchart)
   - Microservices architecture (if applicable)
   - Database architecture (erDiagram)
   - API architecture (sequenceDiagram)
   - Deployment architecture (graph)

2. TECHNICAL STACK RECOMMENDATIONS:
   - Frontend framework selection with justification
   - Backend technology stack
   - Database selection and schema design
   - Infrastructure and deployment strategy
   - Third-party integrations needed

3. COMPONENT ARCHITECTURE:
   - Component hierarchy and relationships
   - State management strategy
   - Data flow patterns
   - Reusable component library structure

4. DEVELOPMENT WORKFLOW:
   - Git workflow and branching strategy
   - CI/CD pipeline design
   - Testing strategy (unit, integration, e2e)
   - Code quality and linting setup

5. SCALABILITY CONSIDERATIONS:
   - Performance optimization strategies
   - Caching layers
   - Load balancing approach
   - Monitoring and observability

6. SECURITY ARCHITECTURE:
   - Authentication and authorization
   - Data protection strategies
   - API security measures
   - Compliance considerations

Return comprehensive JSON with all architecture specifications and multiple Mermaid diagrams.
"""
    
    async def _generate_with_ollama(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Generate with Ollama"""
        if not ollama:
            raise Exception("Ollama not available")
        
        response = ollama.chat(
            model='llama3.1',
            messages=[{
                'role': 'user',
                'content': prompt + "\n\nReturn ONLY valid JSON with complete architecture specification."
            }],
            options={'temperature': 0.8, 'top_p': 0.9}
        )
        
        content = response['message']['content']
        content = content.strip().replace('```json', '').replace('```', '')
        return json.loads(content)
    
    async def _generate_with_openai_gpt4(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Generate with OpenAI GPT-4"""
        if not openai or not settings.openai_api_key:
            raise Exception("OpenAI not available")
        
        client = openai.OpenAI(api_key=settings.openai_api_key)
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an elite system architect. Generate comprehensive system architectures with multiple Mermaid diagrams. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=4000,
            temperature=0.9
        )
        
        content = response.choices[0].message.content.strip()
        content = content.replace('```json', '').replace('```', '')
        return json.loads(content)
    
    async def _generate_with_openai_gpt35(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Generate with OpenAI GPT-3.5"""
        if not openai or not settings.openai_api_key:
            raise Exception("OpenAI not available")
        
        client = openai.OpenAI(api_key=settings.openai_api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.8
        )
        
        content = response.choices[0].message.content.strip()
        content = content.replace('```json', '').replace('```', '')
        return json.loads(content)
    
    def _validate_architecture(self, architecture: Dict[str, Any]) -> bool:
        """Validate generated architecture"""
        required_keys = ['system_diagrams', 'tech_stack', 'component_architecture']
        return all(key in architecture for key in required_keys)
    
    def _enhance_architecture(self, architecture: Dict[str, Any], design_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance architecture with design-specific optimizations"""
        
        # Add design-specific enhancements
        enhanced = architecture.copy()
        
        # Add design system integration
        enhanced['design_integration'] = {
            'design_tokens': design_analysis.get('design_system', {}).get('design_tokens', {}),
            'component_mapping': self._map_components_to_architecture(
                design_analysis.get('extracted_components', {}),
                architecture.get('component_architecture', {})
            ),
            'styling_strategy': self._determine_styling_strategy(design_analysis)
        }
        
        # Add project-specific metadata
        enhanced['project_metadata'] = {
            'signature': design_analysis.get('project_signature', ''),
            'figma_link': design_analysis.get('figma_link', ''),
            'complexity_score': self._calculate_complexity_score(design_analysis),
            'recommended_team_size': self._recommend_team_size(design_analysis)
        }
        
        return enhanced
    
    def _map_components_to_architecture(self, extracted_components: Dict[str, Any], component_arch: Dict[str, Any]) -> Dict[str, Any]:
        """Map extracted Figma components to architecture components"""
        mapping = {}
        
        for page, components in extracted_components.items():
            mapping[page] = {
                'figma_components': components,
                'architecture_components': self._suggest_arch_components(components),
                'implementation_priority': self._prioritize_components(components)
            }
        
        return mapping
    
    def _suggest_arch_components(self, components: list) -> list:
        """Suggest architecture components based on Figma components"""
        suggestions = []
        
        for component in components:
            comp_lower = component.lower()
            if any(word in comp_lower for word in ['button', 'btn']):
                suggestions.append('Button')
            elif any(word in comp_lower for word in ['card', 'item']):
                suggestions.append('Card')
            elif any(word in comp_lower for word in ['form', 'input']):
                suggestions.append('Form')
            elif any(word in comp_lower for word in ['nav', 'menu']):
                suggestions.append('Navigation')
            elif any(word in comp_lower for word in ['modal', 'dialog']):
                suggestions.append('Modal')
            else:
                suggestions.append(f'Custom{component}')
        
        return suggestions
    
    def _prioritize_components(self, components: list) -> Dict[str, int]:
        """Prioritize components for implementation"""
        priorities = {}
        
        for component in components:
            comp_lower = component.lower()
            if any(word in comp_lower for word in ['button', 'input', 'form']):
                priorities[component] = 1  # High priority
            elif any(word in comp_lower for word in ['card', 'nav', 'header']):
                priorities[component] = 2  # Medium priority
            else:
                priorities[component] = 3  # Low priority
        
        return priorities
    
    def _determine_styling_strategy(self, design_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Determine optimal styling strategy"""
        
        color_count = len(design_analysis.get('extracted_colors', {}))
        component_count = design_analysis.get('metadata', {}).get('component_count', 0)
        
        if color_count > 10 and component_count > 20:
            strategy = 'design_system_with_tokens'
        elif component_count > 10:
            strategy = 'component_library'
        else:
            strategy = 'utility_first'
        
        return {
            'recommended_strategy': strategy,
            'css_framework': self._recommend_css_framework(strategy),
            'design_token_approach': self._recommend_token_approach(color_count),
            'component_organization': self._recommend_component_org(component_count)
        }
    
    def _recommend_css_framework(self, strategy: str) -> str:
        """Recommend CSS framework based on strategy"""
        frameworks = {
            'design_system_with_tokens': 'Tailwind CSS + Design Tokens',
            'component_library': 'Styled Components + Theme Provider',
            'utility_first': 'Tailwind CSS'
        }
        return frameworks.get(strategy, 'CSS Modules')
    
    def _recommend_token_approach(self, color_count: int) -> str:
        """Recommend design token approach"""
        if color_count > 15:
            return 'Comprehensive token system with semantic naming'
        elif color_count > 5:
            return 'Basic token system with primary/secondary colors'
        else:
            return 'Simple CSS variables'
    
    def _recommend_component_org(self, component_count: int) -> str:
        """Recommend component organization"""
        if component_count > 30:
            return 'Atomic design methodology with strict hierarchy'
        elif component_count > 15:
            return 'Feature-based component organization'
        else:
            return 'Flat component structure'
    
    def _calculate_complexity_score(self, design_analysis: Dict[str, Any]) -> int:
        """Calculate project complexity score (1-10)"""
        
        score = 1
        
        # Add points for components
        component_count = design_analysis.get('metadata', {}).get('component_count', 0)
        score += min(component_count // 5, 3)
        
        # Add points for colors
        color_count = design_analysis.get('metadata', {}).get('color_count', 0)
        score += min(color_count // 3, 2)
        
        # Add points for pages
        page_count = design_analysis.get('metadata', {}).get('page_count', 0)
        score += min(page_count // 2, 2)
        
        # Add points for design system complexity
        design_system = design_analysis.get('design_system', {})
        if 'components' in design_system:
            score += 2
        
        return min(score, 10)
    
    def _recommend_team_size(self, design_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Recommend team size based on complexity"""
        
        complexity = self._calculate_complexity_score(design_analysis)
        
        if complexity >= 8:
            return {
                'total_developers': '6-8',
                'frontend_developers': '3-4',
                'backend_developers': '2-3',
                'ui_ux_designers': '1-2',
                'project_duration': '4-6 months'
            }
        elif complexity >= 5:
            return {
                'total_developers': '3-5',
                'frontend_developers': '2-3',
                'backend_developers': '1-2',
                'ui_ux_designers': '1',
                'project_duration': '2-4 months'
            }
        else:
            return {
                'total_developers': '2-3',
                'frontend_developers': '1-2',
                'backend_developers': '1',
                'ui_ux_designers': '1',
                'project_duration': '1-2 months'
            }
    
    def _elite_fallback_architecture(self, design_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Elite fallback architecture when LLMs fail"""
        
        project_name = design_analysis.get('project_name', 'Unknown Project')
        signature = design_analysis.get('project_signature', 'fallback')
        
        return {
            'system_diagrams': {
                'high_level_architecture': f"""
flowchart TD
    A[{project_name} Frontend] --> B[API Gateway]
    B --> C[Authentication Service]
    B --> D[Core Application Service]
    D --> E[Database Layer]
    D --> F[File Storage]
    G[Admin Dashboard] --> B
    H[Mobile App] --> B
    I[External APIs] --> D
""",
                'database_architecture': f"""
erDiagram
    USER_{signature[:4]} {{
        string id PK
        string email
        string name
        datetime created_at
    }}
    PROJECT_{signature[4:8]} {{
        string id PK
        string user_id FK
        string name
        json design_data
    }}
    COMPONENT_{signature[8:]} {{
        string id PK
        string project_id FK
        string type
        json properties
    }}
""",
                'api_flow': f"""
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as API
    participant D as Database
    
    U->>F: Access {project_name}
    F->>A: Authenticate
    A->>D: Verify User
    D-->>A: User Data
    A-->>F: Auth Token
    F->>A: Request Data
    A->>D: Query Data
    D-->>A: Results
    A-->>F: Response
    F-->>U: Render UI
"""
            },
            'tech_stack': {
                'frontend': {
                    'framework': 'React with TypeScript',
                    'styling': 'Tailwind CSS + Design Tokens',
                    'state_management': 'Zustand',
                    'routing': 'React Router',
                    'build_tool': 'Vite'
                },
                'backend': {
                    'framework': 'FastAPI',
                    'database': 'PostgreSQL',
                    'orm': 'SQLAlchemy',
                    'authentication': 'JWT + OAuth2',
                    'api_docs': 'OpenAPI/Swagger'
                },
                'infrastructure': {
                    'containerization': 'Docker',
                    'orchestration': 'Docker Compose',
                    'deployment': 'Vercel + Railway',
                    'monitoring': 'Sentry + LogRocket'
                }
            },
            'component_architecture': {
                'atomic_design': {
                    'atoms': ['Button', 'Input', 'Icon', 'Typography'],
                    'molecules': ['SearchBox', 'FormField', 'Card'],
                    'organisms': ['Header', 'Sidebar', 'DataTable'],
                    'templates': ['DashboardLayout', 'FormLayout'],
                    'pages': ['HomePage', 'DashboardPage', 'SettingsPage']
                },
                'state_management': {
                    'global_state': ['user', 'theme', 'notifications'],
                    'local_state': ['form_data', 'ui_state', 'cache'],
                    'server_state': ['api_data', 'mutations', 'queries']
                }
            },
            'development_workflow': {
                'git_strategy': 'GitFlow with feature branches',
                'ci_cd': 'GitHub Actions with automated testing',
                'testing': 'Jest + React Testing Library + Playwright',
                'code_quality': 'ESLint + Prettier + Husky'
            }
        }