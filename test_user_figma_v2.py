"""
Test with User Provided Figma Data (Standalone)
"""
import sys
import os
import asyncio
sys.path.insert(0, os.path.dirname(__file__))

from app.services.elite_figma_parser import EliteFigmaParser
from app.services.diagram_generator import generate_dynamic_diagrams
from app.services.flow_generator import FlowGenerator
from app.services.pdf_service import PDFService
from app.core.config import settings

async def run_user_test():
    figma_link = "https://www.figma.com/community/file/1575754080520858931/login-pagejason"
    project_name = "Login Page"
    
    print("=" * 70)
    print("USER FIGMA DATA TEST")
    print("=" * 70)
    print(f"\nProject: {project_name}")
    print(f"Figma Link: {figma_link}")
    print(f"Token configured: {settings.figma_access_token[:10]}...")
    print("=" * 70)
    
    # Step 1: Parse Figma Design
    print("\n[STEP 1/4] Parsing Figma Design...")
    print("-" * 70)
    
    try:
        parser = EliteFigmaParser()
        design_data = await parser.parse_figma_design(figma_link, project_name)
        
        print(f"[SUCCESS] Design system extracted")
        print(f"  - Extraction Method: {design_data.get('metadata', {}).get('extraction_method', 'unknown')}")
        print(f"  - Colors Found: {design_data.get('metadata', {}).get('color_count', 0)}")
        print(f"  - Components Found: {design_data.get('metadata', {}).get('component_count', 0)}")
        
        # Convert to metadata format
        design_metadata = {
            'colors': design_data.get('extracted_colors', {}),
            'fonts': design_data.get('extracted_typography', {}),
            'components': design_data.get('extracted_components', {}),
            'layout': {
                'structure': {
                    'raw_page_names': design_data.get('pages', []),
                    'raw_component_names': [
                        comp for comps in design_data.get('extracted_components', {}).values() 
                        for comp in (comps if isinstance(comps, list) else [])
                    ]
                }
            }
        }
        
        # Merge LLM data
        if 'design_system' in design_data:
            design_system = design_data['design_system']
            if isinstance(design_system, dict) and 'design_tokens' in design_system:
                tokens = design_system['design_tokens']
                if 'colors' in tokens and isinstance(tokens['colors'], dict):
                    design_metadata['colors'].update(tokens['colors'])
        
    except Exception as e:
        print(f"[FAILED] Figma parsing error: {e}")
        return
    
    # Step 2: Generate Diagrams
    print("\n[STEP 2/4] Generating Diagrams...")
    print("-" * 70)
    
    try:
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        if diagrams:
            print(f"[SUCCESS] Generated {len(diagrams)} diagrams")
            for name in diagrams:
                print(f"  - {name}")
    except Exception as e:
        print(f"[FAILED] Diagram generation error: {e}")
        diagrams = {}
    
    # Step 3: Generate SDLC
    print("\n[STEP 3/4] Generating SDLC Documentation...")
    print("-" * 70)
    
    try:
        flow_gen = FlowGenerator()
        sdlc_doc = flow_gen.generate_sdlc_flow(project_name, design_metadata)
        print(f"[SUCCESS] SDLC documentation generated ({len(sdlc_doc)} chars)")
    except Exception as e:
        print(f"[FAILED] SDLC generation error: {e}")
        sdlc_doc = f"# {project_name}\n\nSDLC documentation generation failed."
    
    # Step 4: Create PDF
    print("\n[STEP 4/4] Creating PDF...")
    print("-" * 70)
    
    try:
        pdf_service = PDFService()
        output_path = f"user_test_{project_name.lower().replace(' ', '_')}.pdf"
        
        pdf_service.generate_project_pdf(
            project_name=project_name,
            figma_link=figma_link,
            design_metadata=design_metadata,
            flow_text=sdlc_doc,
            output_path=output_path,
            figma_diagrams=diagrams
        )
        
        print(f"[SUCCESS] PDF generated: {output_path}")
        print(f"Size: {os.path.getsize(output_path)} bytes")
        
    except Exception as e:
        print(f"[FAILED] PDF generation error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_user_test())
