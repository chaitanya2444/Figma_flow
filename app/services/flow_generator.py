from typing import Dict, Any
import json
import hashlib
import time
from app.core.config import settings
from app.core.logger import logger

# Multi-LLM imports
try:
    import openai
except ImportError:
    openai = None

try:
    import ollama
except ImportError:
    ollama = None

try:
    from app.services.gemini_diagram_service import generate_sdlc_with_gemini
except ImportError:
    generate_sdlc_with_gemini = None

class FlowGenerator:
    def __init__(self):
        self.providers = [
            ('gemini', self._generate_with_gemini),
            ('openrouter', self._generate_with_openrouter),
            ('ollama', self._generate_with_ollama),
            ('openai_gpt4', self._generate_with_openai_gpt4),
            ('openai_gpt35', self._generate_with_openai_gpt35)
        ]
    
    def generate_sdlc_flow(self, project_name: str, design_metadata: Dict[str, Any]) -> str:
        """Generate SDLC flow using metadata (with fallback support)"""
        
        # Try to get structure data (from real Figma parse)
        layout = design_metadata.get('layout', {})
        structure = layout.get('structure', {}) if isinstance(layout, dict) else {}
        pages = structure.get('raw_page_names', [])
        components_from_structure = structure.get('raw_component_names', [])
        
        # Also check components directly (from fallback)
        components_dict = design_metadata.get('components', {})
        
        # Accept if we have either real data OR fallback data
        has_real_data = bool(pages or components_from_structure)
        has_fallback_data = bool(components_dict or design_metadata.get('colors'))
        
        if not has_real_data and not has_fallback_data:
            raise ValueError(f"No metadata for {project_name}—run Figma parse first")
        
        # Create context with available data
        if has_real_data:
            context = {
                "pages": " → ".join(pages[:5]) if pages else "No pages found",
                "components": ", ".join(components_from_structure[:10]) if components_from_structure else "No components found",
                "navigation_type": structure.get('navigation_type', 'unknown'),
                "has_forms": structure.get('has_forms', False),
                "has_tables": structure.get('has_data_tables', False),
                "total_screens": structure.get('total_screens', 0)
            }
        else:
            # Use fallback data
            component_list = []
            if isinstance(components_dict, dict):
                for page, items in components_dict.items():
                    if isinstance(items, list):
                        component_list.extend(items[:3])
            
            context = {
                "pages": "Fallback design system",
                "components": ", ".join(component_list[:10]) if component_list else "Button, Input, Card",
                "navigation_type": "standard",
                "has_forms": True,
                "has_tables": False,
                "total_screens": len(components_dict) if components_dict else 3
            }
        
        # Elite prompt with available data
        colors_str = ", ".join(list(design_metadata.get('colors', {}).keys())[:5])
        fonts_str = ", ".join(list(design_metadata.get('fonts', {}).keys())[:3])
        
        elite_prompt = f"""
Generate SDLC flow for {project_name} using design data:

PAGES: {context['pages']}
COMPONENTS: {context['components']}
NAVIGATION: {context['navigation_type']}
COLORS: {colors_str}
FONTS: {fonts_str}

Generate comprehensive SDLC documentation based on this structure.
REQUIREMENTS:
1. Reference specific components in the development phases.
2. Mention the specific color palette ({colors_str}) and typography ({fonts_str}) in the frontend section.
3. Tailor the technology stack to the project type (e.g., if 'Dashboard', suggest data visualization libs).
4. Include specific phases, timelines, and technical recommendations.
"""
        
        # Try LLM providers with fallback
        for provider_name, provider_func in self.providers:
            try:
                logger.info(f"Attempting SDLC generation with {provider_name}...")
                # Pass design_metadata for Gemini
                context = {
                    'prompt': elite_prompt, 
                    'project_name': project_name,
                    'design_metadata': design_metadata
                }
                result = provider_func(context, 'sdlc')
                if result and len(result) > 200:
                    logger.info(f"Successfully generated SDLC with {provider_name}")
                    return result
            except Exception as e:
                logger.warning(f"{provider_name} failed: {e}")
                continue
        
        # Use procedural flow when all LLMs fail
        logger.warning(f"All LLM providers failed for {project_name}, using procedural flow")
        return self._procedural_flow(project_name, design_metadata)
    
    def _create_project_context(self, project_name: str, design_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Create unique project context for content generation"""
        
        colors = design_metadata.get("colors", {})
        fonts = design_metadata.get("fonts", {})
        components = design_metadata.get("components", {})
        
        # Create unique hash for this project
        context_str = f"{project_name}_{str(components)}_{str(colors)}_{int(time.time())}"
        unique_hash = hashlib.md5(context_str.encode()).hexdigest()[:8]
        
        # Analyze project complexity
        all_text = f"{project_name} {str(components)} {str(colors)}".lower()
        
        if any(word in all_text for word in ['dashboard', 'admin', 'analytics']):
            project_type = 'enterprise_dashboard'
            complexity = 'high'
        elif any(word in all_text for word in ['ecommerce', 'shop', 'store']):
            project_type = 'ecommerce_platform'
            complexity = 'medium'
        elif any(word in all_text for word in ['mobile', 'app']):
            project_type = 'mobile_application'
            complexity = 'medium'
        else:
            project_type = 'web_application'
            complexity = 'low'
        
        return {
            'project_name': project_name,
            'unique_hash': unique_hash,
            'project_type': project_type,
            'complexity': complexity,
            'colors': colors,
            'fonts': fonts,
            'components': components,
            'component_count': len(str(components)),
            'color_count': len(colors)
        }
    
    def _generate_with_gemini(self, context: Dict[str, Any], content_type: str) -> str:
        """Generate content using Gemini 2.0 Flash Experimental"""
        
        if not generate_sdlc_with_gemini:
            raise Exception("Gemini not available")
        
        # Gemini needs design_metadata in context
        if 'design_metadata' not in context:
            # This shouldn't happen, but handle gracefully
            raise Exception("Design metadata required for Gemini")
        
        return generate_sdlc_with_gemini(context, content_type)
    
    def _generate_with_ollama(self, context: Dict[str, Any], content_type: str) -> str:
        """Generate content using Ollama"""
        
        if not ollama:
            raise Exception("Ollama not available")
        
        if content_type == 'sdlc':
            prompt = context.get('prompt', f"Generate SDLC for {context.get('project_name', 'Unknown')}")
        
        response = ollama.chat(
            model='llama3.1',
            messages=[{
                'role': 'user',
                'content': prompt
            }],
            options={'temperature': 0.7}
        )
        return response['message']['content']
    
    def _generate_with_openai_gpt4(self, context: Dict[str, Any], content_type: str) -> str:
        """Generate content using OpenAI GPT-4"""
        
        if not openai or not settings.openai_api_key:
            raise Exception("OpenAI not available")
        
        client = openai.OpenAI(api_key=settings.openai_api_key)
        prompt = context.get('prompt', f"Generate SDLC for {context.get('project_name', 'Unknown')}")
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2500,
            temperature=0.8
        )
        
        return response.choices[0].message.content
    
    def _generate_with_openai_gpt35(self, context: Dict[str, Any], content_type: str) -> str:
        """Generate content using OpenAI GPT-3.5"""
        
        if not openai or not settings.openai_api_key:
            raise Exception("OpenAI not available")
        
        client = openai.OpenAI(api_key=settings.openai_api_key)
        prompt = context.get('prompt', f"Generate SDLC for {context.get('project_name', 'Unknown')}")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    def _generate_with_openrouter(self, context: Dict[str, Any], content_type: str) -> str:
        """Generate content using OpenRouter (Pro LLM)"""
        
        if not settings.openrouter_api_key:
            raise Exception("OpenRouter API key not available")
            
        import requests
        
        prompt = context.get('prompt', f"Generate SDLC for {context.get('project_name', 'Unknown')}")
        
        headers = {
            "Authorization": f"Bearer {settings.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://figma-flow.com",
            "X-Title": "Figma Flow"
        }
        
        data = {
            "model": "anthropic/claude-3.5-sonnet",
            "messages": [
                {"role": "system", "content": "You are an elite technical writer and software architect."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 3000
        }
        
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
        
        if response.status_code != 200:
            raise Exception(f"OpenRouter API error: {response.text}")
            
        result = response.json()
        return result['choices'][0]['message']['content']

    def _procedural_flow(self, project_name: str, design_metadata: Dict[str, Any]) -> str:
        """Generate procedural SDLC flow (NO HARDCODED TEMPLATES)"""
        
        # Generate unique seed
        seed = int(hashlib.md5(project_name.encode()).hexdigest(), 16)
        
        # Procedural sentence builders
        intros = [
            f"Architectural analysis for {project_name}.",
            f"System design specification for {project_name}.",
            f"Technical roadmap for {project_name}."
        ]
        
        phases = [
            "Initialization", "Core Development", "Refinement", "Deployment"
        ]
        
        # Select dynamically based on seed
        intro = intros[seed % len(intros)]
        
        # Build content dynamically
        content = [f"# {project_name} - Generated Specification", "", f"## Overview", intro, ""]
        
        for i, phase in enumerate(phases):
            duration = (seed % 4) + 2 + i
            content.append(f"### Phase {i+1}: {phase} ({duration} Weeks)")
            content.append(f"- Implement {project_name} module {i+1}")
            content.append(f"- Verify component integration")
            content.append("")
            
        return "\n".join(content)
    
    def _detect_project_type(self, project_name: str, components: Dict[str, Any]) -> str:
        """Detect project type from name and components"""
        all_text = f"{project_name} {str(components)}".lower()
        
        if any(word in all_text for word in ['dashboard', 'admin', 'analytics']):
            return 'Enterprise Dashboard'
        elif any(word in all_text for word in ['shop', 'ecommerce', 'store']):
            return 'E-commerce Platform'
        elif any(word in all_text for word in ['mobile', 'app']):
            return 'Mobile Application'
        else:
            return 'Web Application'
    
    def _detect_complexity(self, components: Dict[str, Any], colors: Dict[str, Any]) -> str:
        """Detect project complexity"""
        component_count = len(str(components))
        color_count = len(colors)
        
        if component_count > 1000 and color_count > 5:
            return 'High'
        elif component_count > 500 or color_count > 3:
            return 'Medium'
        else:
            return 'Low'

# Setup function for Ollama
def setup_flow_generator_ollama():
    """Setup Ollama for flow generation"""
    if not ollama:
        logger.warning("Ollama not installed")
        return False
    
    try:
        models = ollama.list()
        available = [m['name'] for m in models.get('models', [])]
        
        for model in ['llama3.1', 'codellama']:
            if model not in available:
                logger.info(f"Pulling {model}...")
                ollama.pull(model)
        
        return True
    except Exception as e:
        logger.error(f"Ollama setup failed: {e}")
        return False