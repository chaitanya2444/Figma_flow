"""
Multi-LLM diagram generator with Ollama integration for unique content
"""
import json
import time
import hashlib
from typing import Dict, Any, Optional
from app.core.config import settings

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
    from app.services.gemini_diagram_service import generate_with_gemini
except ImportError:
    generate_with_gemini = None

def generate_dynamic_diagrams(project_name: str, figma_link: str, design_metadata: Dict[str, Any]) -> Dict[str, str]:
    """Generate completely unique diagrams using multiple LLM providers"""
    
    # Create unique project signature
    project_signature = _create_project_signature(project_name, figma_link, design_metadata)
    
    # Try multiple LLM providers in order (Gemini first for elite diagrams)
    providers = [
        ('gemini', _generate_with_gemini),
        ('openrouter', _generate_with_openrouter),
        ('ollama', _generate_with_ollama),
        ('openai_gpt4', _generate_with_openai_gpt4),
        ('openai_gpt35', _generate_with_openai_gpt35)
    ]
    
    for provider_name, provider_func in providers:
        try:
            print(f"Attempting diagram generation with {provider_name}...")
            result = provider_func(project_signature, design_metadata)
            if result and _validate_diagrams(result):
                print(f"Successfully generated diagrams with {provider_name}")
                return result
        except Exception as e:
            print(f"{provider_name} failed: {e}")
            continue
    
    # Procedural fallback
    print("All LLM providers failed, using procedural fallback")
    return _procedural_diagrams(project_signature, design_metadata)

def _create_project_signature(project_name: str, figma_link: str, design_metadata: Dict[str, Any]) -> Dict[str, Any]:
    """Create unique project signature for diagram generation"""
    
    timestamp = int(time.time())
    components = design_metadata.get('components', {})
    colors = design_metadata.get('colors', {})
    
    # Create unique hash
    hash_input = f"{project_name}_{figma_link}_{str(components)}_{str(colors)}_{timestamp}"
    unique_hash = hashlib.md5(hash_input.encode()).hexdigest()[:12]
    
    # Extract real component names
    component_names = []
    if isinstance(components, dict):
        for page, items in components.items():
            if isinstance(items, list):
                component_names.extend(items[:3])
            component_names.append(page)
    
    # Analyze project type
    all_text = f"{project_name} {str(components)} {str(colors)}".lower()
    
    if any(word in all_text for word in ['dashboard', 'admin', 'analytics']):
        project_type = 'dashboard'
        complexity = 'high'
    elif any(word in all_text for word in ['ecommerce', 'shop', 'store']):
        project_type = 'ecommerce'
        complexity = 'medium'
    elif any(word in all_text for word in ['mobile', 'app']):
        project_type = 'mobile'
        complexity = 'medium'
    else:
        project_type = 'web'
        complexity = 'low'
    
    return {
        'project_name': project_name,
        'unique_hash': unique_hash,
        'timestamp': timestamp,
        'component_names': component_names[:8],
        'project_type': project_type,
        'complexity': complexity,
        'color_count': len(colors),
        'component_count': len(component_names)
    }

def _generate_with_gemini(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate elite diagrams using Gemini 2.0 Flash Experimental"""
    
    if not generate_with_gemini:
        raise Exception("Gemini service not available")
    
    try:
        return generate_with_gemini(signature, metadata)
    except Exception as e:
        print(f"Gemini generation failed: {e}")
        raise

def _generate_with_ollama(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate diagrams using Ollama (local LLM)"""
    
    if not ollama:
        raise Exception("Ollama not available")
    
    prompt = f"""
Generate 3 unique Mermaid diagrams for project: {signature['project_name']}
Unique ID: {signature['unique_hash']}
Project Type: {signature['project_type']}
Components: {signature['component_names']}

Create completely different diagrams:
1. System Architecture (flowchart)
2. Database Schema (erDiagram) 
3. User Flow (graph)

Use ONLY the provided component names. Make each diagram unique.

Return ONLY valid JSON:
{{
  "System Architecture": "flowchart TD\\n    A[...]",
  "Database Schema": "erDiagram\\n    USER {{",
  "User Flow": "graph LR\\n    Start[...]"
}}
"""
    
    try:
        response = ollama.chat(
            model='llama3.1',
            messages=[{
                'role': 'user',
                'content': prompt
            }],
            options={
                'temperature': 0.8,
                'top_p': 0.9
            }
        )
        
        content = response['message']['content']
        content = content.strip().replace('```json', '').replace('```', '')
        return json.loads(content)
        
    except Exception as e:
        print(f"Ollama generation failed: {e}")
        try:
            response = ollama.chat(
                model='codellama',
                messages=[{'role': 'user', 'content': prompt}]
            )
            content = response['message']['content'].strip().replace('```json', '').replace('```', '')
            return json.loads(content)
        except:
            raise Exception("All Ollama models failed")

def _generate_with_openai_gpt4(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate with OpenAI GPT-4"""
    
    if not openai or not settings.openai_api_key:
        raise Exception("OpenAI not available")
    
    client = openai.OpenAI(api_key=settings.openai_api_key)
    
    prompt = f"""
Project: {signature['project_name']}
Unique Hash: {signature['unique_hash']}
Real Components: {signature['component_names']}
Type: {signature['project_type']}

Generate 3 COMPLETELY UNIQUE Mermaid diagrams using the exact component names provided.
Each diagram must be different from any previous generation.

Return JSON with:
- "System Architecture": flowchart diagram
- "Database Schema": erDiagram 
- "User Flow": graph diagram

Use ONLY the provided component names. No generic names.
"""
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": f"Generate unique diagrams for hash {signature['unique_hash']}. Use only provided component names. Return valid JSON only."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=2000,
        temperature=0.9
    )
    
    content = response.choices[0].message.content.strip()
    content = content.replace('```json', '').replace('```', '')
    return json.loads(content)

def _generate_with_openrouter(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate EPIC diagrams with OpenRouter using DEEP design metadata"""
    
    if not settings.openrouter_api_key:
        raise Exception("OpenRouter API key not available")
        
    import requests
    
    # Extract rich metadata
    colors = metadata.get('colors', {})
    fonts = metadata.get('fonts', {})
    components = metadata.get('components', {})
    
    # Format context
    color_list = "\n".join([f"- {k}: {v}" for k, v in list(colors.items())[:10]])
    font_list = "\n".join([f"- {k}: {v}" for k, v in list(fonts.items())[:5]])
    
    # Create component summary
    comp_summary = ""
    if isinstance(components, dict):
        for page, items in list(components.items())[:5]:
            if isinstance(items, list):
                comp_summary += f"\nPage '{page}': {', '.join(items[:5])}"
    
    prompt = f"""
You are an elite software architect and UI/UX designer.
Project: {signature['project_name']}
Project Type: {signature['project_type']}

DESIGN SYSTEM (Use these EXACT details):
COLORS:
{color_list}

TYPOGRAPHY:
{font_list}

COMPONENTS & STRUCTURE:
{comp_summary}

Generate 3 EPIC, HIGHLY DETAILED, and INTELLIGENT Mermaid diagrams.
These must be "Elite Tier" diagrams that perfectly reflect the Figma design.

1. **System Architecture (flowchart)**:
   - Use `classDef` to apply the EXACT HEX CODES from the Colors section.
   - Example: `classDef primary fill:{colors.get('primary', '#333')},stroke:#333,color:#fff;`
   - Map specific components to the architecture (e.g., if 'Checkout' component exists, show Payment Service).
   - Show data flow direction and protocols.

2. **Database Schema (erDiagram)**:
   - Infer schema based on the actual components found (e.g., if 'User Profile' exists, create detailed User table).
   - Include specific fields (PK, FK, data types).

3. **User Flow (graph)**:
   - Create a journey based on the REAL pages found in the design.
   - Use the specific component names as steps in the flow.
   - Style the nodes using the project's color palette.

Return ONLY valid JSON with no markdown formatting:
{{
  "System Architecture": "flowchart TD\\n...",
  "Database Schema": "erDiagram\\n...",
  "User Flow": "graph TD\\n..."
}}
"""

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://figma-flow.com",
        "X-Title": "Figma Flow"
    }
    
    data = {
        "model": "anthropic/claude-3.5-sonnet",
        "messages": [
            {"role": "system", "content": "You are an expert system architect. Output ONLY valid JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 3000
    }
    
    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
    
    if response.status_code != 200:
        raise Exception(f"OpenRouter API error: {response.text}")
        
    result = response.json()
    content = result['choices'][0]['message']['content'].strip()
    
    # Clean up markdown if present
    content = content.replace('```json', '').replace('```', '')
    
    return json.loads(content)

def _generate_with_openai_gpt35(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate with OpenAI GPT-3.5"""
    
    if not openai or not settings.openai_api_key:
        raise Exception("OpenAI not available")
    
    client = openai.OpenAI(api_key=settings.openai_api_key)
    
    prompt = f"""
Create unique Mermaid diagrams for: {signature['project_name']}
Components: {signature['component_names']}
Hash: {signature['unique_hash']}
 
Generate JSON with 3 different diagrams using the component names.
"""
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500,
        temperature=0.8
    )
    
    content = response.choices[0].message.content.strip()
    content = content.replace('```json', '').replace('```', '')
    return json.loads(content)

def _validate_diagrams(diagrams: Dict[str, str]) -> bool:
    """Validate that diagrams are properly formatted"""
    
    required_keys = ['System Architecture', 'Database Schema', 'User Flow']
    
    for key in required_keys:
        if key not in diagrams or not diagrams[key]:
            return False
        
        # Check if it contains basic Mermaid syntax
        content = diagrams[key]
        if not any(keyword in content for keyword in ['flowchart', 'graph', 'erDiagram', 'sequenceDiagram']):
            return False
    
    return True

def _procedural_diagrams(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, str]:
    """Generate procedural diagrams (NO HARDCODED TEMPLATES)"""
    
    project_name = signature['project_name']
    components = signature['component_names']
    
    # Generate nodes dynamically
    nodes = []
    if components:
        nodes = [c.replace(' ', '_') for c in components[:5]]
    else:
        nodes = [f"Module_{i}" for i in range(1, 4)]
        
    # Build Flowchart dynamically
    flowchart = ["flowchart TD", f"    Start[{project_name}]"]
    for i, node in enumerate(nodes):
        flowchart.append(f"    Start --> {node}")
        if i > 0:
            flowchart.append(f"    {nodes[i-1]} --> {node}")
            
    # Build ER Diagram dynamically
    er_diagram = ["erDiagram"]
    for node in nodes:
        er_diagram.append(f"    {node.upper()} {{")
        er_diagram.append(f"        string id PK")
        er_diagram.append(f"        string name")
        er_diagram.append(f"    }}")
        
    # Build User Flow dynamically
    user_flow = ["graph LR", "    Start((Start))"]
    for node in nodes:
        user_flow.append(f"    Start --> {node}")
        
    return {
        "System Architecture": "\n".join(flowchart),
        "Database Schema": "\n".join(er_diagram),
        "User Flow": "\n".join(user_flow)
    }

# Ollama setup helper
def setup_ollama():
    """Setup Ollama with required models"""
    if not ollama:
        print("Ollama not installed. Install with: pip install ollama")
        return False
    
    try:
        # Check if models are available
        models = ollama.list()
        available_models = [model['name'] for model in models.get('models', [])]
        
        required_models = ['llama3.1', 'codellama']
        for model in required_models:
            if model not in available_models:
                print(f"Pulling {model} model...")
                ollama.pull(model)
        
        return True
    except Exception as e:
        print(f"Ollama setup failed: {e}")
        return False