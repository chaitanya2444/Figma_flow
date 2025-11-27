"""
Gemini Diagram Service - Elite System Architecture Diagram Generation
Uses Google's Gemini 2.0 Flash Experimental for intelligent, design-aware diagrams
"""
import json
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logger import logger

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class GeminiDiagramService:
    """Generate elite system architecture diagrams using Gemini"""
    
    def __init__(self):
        if not genai:
            raise ImportError("google-generativeai package not installed. Run: pip install google-generativeai")
        
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not configured in environment")
        
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def generate_diagrams(self, signature: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate elite Mermaid diagrams with deep Figma integration
        
        Args:
            signature: Project signature with name, hash, type, components
            metadata: Full Figma design metadata (colors, fonts, components, layout)
        
        Returns:
            Dict with diagram names as keys and Mermaid code as values
        """
        
        prompt = self._build_elite_prompt(signature, metadata)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.7,
                    'top_p': 0.95,
                    'top_k': 40,
                    'max_output_tokens': 8192,
                    'response_mime_type': 'application/json'
                }
            )
            
            # Parse JSON response
            diagrams = json.loads(response.text)
            
            # Validate diagrams
            if self._validate_diagrams(diagrams):
                logger.info(f"Successfully generated {len(diagrams)} diagrams with Gemini")
                return diagrams
            else:
                logger.warning("Gemini diagrams failed validation")
                return {}
                
        except Exception as e:
            logger.error(f"Gemini diagram generation failed: {e}")
            raise
    
    def _build_elite_prompt(self, signature: Dict[str, Any], metadata: Dict[str, Any]) -> str:
        """Build sophisticated prompt with full Figma context"""
        
        # Extract design metadata
        colors = metadata.get('colors', {})
        fonts = metadata.get('fonts', {})
        components = metadata.get('components', {})
        layout = metadata.get('layout', {})
        
        # Format colors for prompt
        color_palette = self._format_colors(colors)
        
        # Format typography
        typography = self._format_fonts(fonts)
        
        # Format component structure
        component_tree = self._format_components(components)
        
        # Extract layout insights
        layout_info = self._extract_layout_info(layout)
        
        prompt = f"""You are an elite software architect and system designer with deep expertise in creating professional, production-ready system architecture diagrams.

PROJECT CONTEXT:
- Name: {signature['project_name']}
- Type: {signature['project_type']}
- Complexity: {signature['complexity']}
- Unique ID: {signature['unique_hash']}

FIGMA DESIGN SYSTEM:
{color_palette}

{typography}

{component_tree}

{layout_info}

TASK:
Generate 5 ELITE-TIER Mermaid diagrams that perfectly reflect this Figma design. These must be production-ready, highly detailed, and intelligently designed.

DIAGRAM REQUIREMENTS:

1. **System Architecture** (flowchart TD):
   - Map the component structure to a microservices/layered architecture
   - Use `classDef` to apply EXACT hex codes from the color palette
   - Show clear separation of concerns (Frontend, Backend, Database, External Services)
   - Include specific technologies inferred from component types
   - Add data flow arrows with protocols (REST, GraphQL, WebSocket)
   - Example styling: `classDef primary fill:{list(colors.values())[0] if colors else '#4F46E5'},stroke:#333,color:#fff;`

2. **Database Schema** (erDiagram):
   - Infer tables from component names (e.g., "UserProfile" → USER table)
   - Include realistic fields with data types (varchar, int, timestamp, json)
   - Show primary keys (PK), foreign keys (FK), and relationships
   - Add indexes for performance-critical fields
   - Reflect the actual data model needed for the components

3. **User Flow** (graph TD):
   - Create an end-to-end user journey using REAL page/component names
   - Show decision points, error states, and success paths
   - Apply color styling using the Figma palette
   - Include authentication flows if relevant
   - Show state transitions clearly

4. **Component Hierarchy** (graph TD):
   - Visualize the design system component structure
   - Show parent-child relationships between components
   - Group by feature areas or pages
   - Use subgraphs for logical grouping
   - Apply consistent styling

5. **Data Flow Diagram** (flowchart LR):
   - Show how data moves through the system
   - Include data sources, transformations, and destinations
   - Show caching layers, APIs, and storage
   - Indicate data formats (JSON, XML, Binary)
   - Highlight critical data paths

CRITICAL REQUIREMENTS:
- Use ONLY the actual component names, colors, and structure from the Figma design
- Apply the exact hex color codes provided
- Make diagrams detailed and production-ready (not generic templates)
- Ensure all Mermaid syntax is valid
- Include subgraphs where appropriate for organization
- Add meaningful labels and descriptions

OUTPUT FORMAT:
Return ONLY valid JSON with this exact structure:
{{
  "System Architecture": "flowchart TD\\n    ...",
  "Database Schema": "erDiagram\\n    ...",
  "User Flow": "graph TD\\n    ...",
  "Component Hierarchy": "graph TD\\n    ...",
  "Data Flow Diagram": "flowchart LR\\n    ..."
}}

Do not include markdown formatting, explanations, or any text outside the JSON object.
"""
        
        return prompt
    
    def _format_colors(self, colors: Dict[str, Any]) -> str:
        """Format color palette for prompt"""
        if not colors:
            return "COLORS: No colors extracted (use default professional palette)"
        
        color_list = []
        for name, value in list(colors.items())[:10]:
            color_list.append(f"  - {name}: {value}")
        
        return "COLORS:\n" + "\n".join(color_list)
    
    def _format_fonts(self, fonts: Dict[str, Any]) -> str:
        """Format typography for prompt"""
        if not fonts:
            return "TYPOGRAPHY: Standard web fonts"
        
        font_list = []
        for name, details in list(fonts.items())[:5]:
            if isinstance(details, dict):
                font_list.append(f"  - {name}: {details.get('family', 'Unknown')}")
            else:
                font_list.append(f"  - {name}: {details}")
        
        return "TYPOGRAPHY:\n" + "\n".join(font_list)
    
    def _format_components(self, components: Dict[str, Any]) -> str:
        """Format component structure for prompt"""
        if not components:
            return "COMPONENTS: No components extracted"
        
        comp_list = ["COMPONENT STRUCTURE:"]
        
        if isinstance(components, dict):
            for page, items in list(components.items())[:8]:
                if isinstance(items, list):
                    comp_list.append(f"  Page '{page}':")
                    for item in items[:6]:
                        comp_list.append(f"    - {item}")
                else:
                    comp_list.append(f"  - {page}")
        
        return "\n".join(comp_list)
    
    def _extract_layout_info(self, layout: Dict[str, Any]) -> str:
        """Extract layout insights"""
        if not layout:
            return "LAYOUT: Standard web layout"
        
        structure = layout.get('structure', {})
        
        info = ["LAYOUT INSIGHTS:"]
        
        if isinstance(structure, dict):
            nav_type = structure.get('navigation_type', 'unknown')
            has_forms = structure.get('has_forms', False)
            has_tables = structure.get('has_data_tables', False)
            total_screens = structure.get('total_screens', 0)
            
            info.append(f"  - Navigation: {nav_type}")
            info.append(f"  - Forms: {'Yes' if has_forms else 'No'}")
            info.append(f"  - Data Tables: {'Yes' if has_tables else 'No'}")
            info.append(f"  - Total Screens: {total_screens}")
        
        return "\n".join(info)
    
    def _validate_diagrams(self, diagrams: Dict[str, str]) -> bool:
        """Validate generated diagrams"""
        
        required_keys = [
            'System Architecture',
            'Database Schema',
            'User Flow',
            'Component Hierarchy',
            'Data Flow Diagram'
        ]
        
        for key in required_keys:
            if key not in diagrams or not diagrams[key]:
                logger.warning(f"Missing diagram: {key}")
                return False
            
            content = diagrams[key]
            
            # Check for valid Mermaid syntax
            valid_keywords = ['flowchart', 'graph', 'erDiagram', 'sequenceDiagram', 'classDiagram']
            if not any(keyword in content for keyword in valid_keywords):
                logger.warning(f"Invalid Mermaid syntax in {key}")
                return False
            
            # Check minimum length (avoid trivial diagrams)
            if len(content) < 50:
                logger.warning(f"Diagram too short: {key}")
                return False
        
        return True
    
    def generate_sdlc_flow(self, project_name: str, design_metadata: Dict[str, Any]) -> str:
        """Generate SDLC documentation using Gemini"""
        
        # Extract metadata
        layout = design_metadata.get('layout', {})
        structure = layout.get('structure', {}) if isinstance(layout, dict) else {}
        pages = structure.get('raw_page_names', [])
        components_from_structure = structure.get('raw_component_names', [])
        
        components_dict = design_metadata.get('components', {})
        colors = design_metadata.get('colors', {})
        fonts = design_metadata.get('fonts', {})
        
        # Build context
        colors_str = ", ".join(list(colors.keys())[:5])
        fonts_str = ", ".join(list(fonts.keys())[:3])
        pages_str = " → ".join(pages[:5]) if pages else "No pages found"
        components_str = ", ".join(components_from_structure[:10]) if components_from_structure else "No components found"
        
        prompt = f"""You are an elite technical writer and software architect.

Generate comprehensive SDLC (Software Development Life Cycle) documentation for: {project_name}

DESIGN CONTEXT:
- Pages: {pages_str}
- Components: {components_str}
- Color Palette: {colors_str}
- Typography: {fonts_str}

REQUIREMENTS:
1. Create a detailed project overview
2. Define specific development phases with timelines
3. Recommend technology stack based on the component structure
4. Include testing strategy
5. Outline deployment plan
6. Reference the ACTUAL components, colors, and fonts from the design

OUTPUT:
Generate professional, detailed SDLC documentation in markdown format.
Include specific recommendations tailored to this project's design system.
"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.7,
                    'max_output_tokens': 4096
                }
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini SDLC generation failed: {e}")
            raise


# Helper function for integration
def generate_with_gemini(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """
    Wrapper function for Gemini diagram generation
    Used by diagram_generator.py
    """
    try:
        service = GeminiDiagramService()
        return service.generate_diagrams(signature, metadata)
    except Exception as e:
        logger.error(f"Gemini service error: {e}")
        return None


def generate_sdlc_with_gemini(context: Dict[str, Any], content_type: str) -> str:
    """
    Wrapper function for Gemini SDLC generation
    Used by flow_generator.py
    """
    try:
        service = GeminiDiagramService()
        project_name = context.get('project_name', 'Unknown Project')
        
        # For SDLC, we need to pass design metadata
        # This will be provided by flow_generator
        design_metadata = context.get('design_metadata', {})
        
        return service.generate_sdlc_flow(project_name, design_metadata)
    except Exception as e:
        logger.error(f"Gemini SDLC service error: {e}")
        raise
