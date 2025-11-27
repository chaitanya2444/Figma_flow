import httpx
import json
from typing import Dict, Any
from app.core.config import settings
from app.core.logger import logger

async def parse_figma(figma_link: str) -> Dict[str, Any]:
    """Parse Figma file and extract real structural data - NO MOCKS"""
    # Extract file key from URL
    if '/file/' not in figma_link:
        raise ValueError(f"Invalid Figma URL: {figma_link}")
    file_key = figma_link.split('/file/')[1].split('/')[0]
    
    url = f"https://api.figma.com/v1/files/{file_key}"
    headers = {"X-Figma-Token": settings.figma_token} if settings.figma_token else {}
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            
            logger.info(f"Figma API success for {file_key}: {len(data.get('document', {}).get('children', []))} top-level nodes")
            
            # Extract REAL structure
            pages = []
            components = []
            
            def traverse(node: Dict[str, Any]):
                if node.get('type') == 'CANVAS' or node.get('type') == 'FRAME':
                    pages.append({
                        "name": node.get('name', 'Unnamed Page'),
                        "type": node['type']
                    })
                if node.get('type') in ['COMPONENT', 'COMPONENT_SET', 'INSTANCE']:
                    components.append({
                        "name": node.get('name', 'Unnamed Component'),
                        "type": node['type']
                    })
                if 'children' in node:
                    for child in node['children']:
                        traverse(child)
            
            traverse(data.get('document', {}))
            
            # Colors & Fonts extraction
            colors = []
            fonts = []
            def extract_styles(node: Dict[str, Any]):
                if 'fills' in node and node['fills']:
                    for fill in node['fills']:
                        if fill.get('type') == 'SOLID' and 'color' in fill:
                            color = fill['color']
                            r = int(color.get('r', 0) * 255)
                            g = int(color.get('g', 0) * 255)
                            b = int(color.get('b', 0) * 255)
                            colors.append(f"#{r:02x}{g:02x}{b:02x}")
                if 'style' in node and node['style'].get('fontFamily'):
                    fonts.append(node['style']['fontFamily'])
                if 'children' in node:
                    for child in node['children']:
                        extract_styles(child)
            
            extract_styles(data.get('document', {}))
            
            metadata = {
                "colors": list(set(colors))[:20],
                "fonts": list(set(fonts))[:10],
                "components": {p['name']: [c['name'] for c in components] for p in pages[:5]},
                "pages": [p['name'] for p in pages][:20],
                "structure": {
                    "raw_page_names": [p['name'] for p in pages],
                    "raw_component_names": [c['name'] for c in components],
                    "has_sidebar": any("sidebar" in c['name'].lower() for c in components),
                    "has_bottom_tabs": any("tab" in c['name'].lower() for c in components),
                    "has_data_tables": any(any(x in c['name'].lower() for x in ["table", "grid", "list"]) for c in components),
                    "has_forms": any(any(x in p['name'].lower() for x in ["form", "signup", "login"]) for p in pages),
                    "has_chat_realtime": any(any(x in c['name'].lower() for x in ["chat", "message", "live"]) for c in components),
                    "has_auth_flow": any(any(x in p['name'].lower() for x in ["login", "signup", "auth"]) for p in pages),
                    "total_screens": len(pages),
                    "total_components": len(components),
                    "navigation_type": "sidebar" if any("sidebar" in c['name'].lower() for c in components) else "bottom_tabs" if any("tab" in c['name'].lower() for c in components) else "top_nav"
                },
                "total_screens": len(pages),
                "total_components": len(components)
            }
            
            if len(colors) == 0:
                logger.warning("No colors extracted—check Figma visibility")
            if len(pages) == 0:
                logger.error("No pages found—Figma might be empty or private")
            
            logger.info(f"Extracted: {len(pages)} pages, {len(components)} components")
            return metadata
            
    except httpx.HTTPStatusError as e:
        logger.error(f"Figma API error {e.response.status_code}: {e.response.text}")
        if e.response.status_code == 401:
            raise ValueError("Missing/invalid FIGMA_TOKEN—set in .env")
        raise
    except Exception as e:
        logger.error(f"Unexpected parse error: {str(e)}")
        raise

class FigmaParser:
    async def parse_figma_file(self, figma_url: str) -> Dict[str, Any]:
        return await parse_figma(figma_url)

