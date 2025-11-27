#!/usr/bin/env python3
"""
End-to-end test for PDF generation after fixing the parser
"""
import sys
import os
import asyncio

sys.path.append(os.getcwd())

from app.services.elite_figma_parser import EliteFigmaParser
from app.services.pdf_service import PDFService
from app.services.figma_style_generator import generate_figma_style_diagrams
from app.services.flow_generator import FlowGenerator

async def test_complete_flow():
    """Test the complete flow: parse -> generate flow -> generate PDF"""
    
    print("=" * 60)
    print("TESTING COMPLETE PDF GENERATION FLOW")
    print("=" * 60)
    
    # Test data
    project_name = "Test Healthcare Dashboard"
    figma_link = "https://www.figma.com/file/test123/healthcare"
    
    # Step 1: Parse Figma (with fallbacks)
    print("\n[1/4] Parsing Figma design...")
    parser = EliteFigmaParser()
    analysis = await parser.parse_figma_design(figma_link, project_name)
    
    # Extract metadata
    design_system = analysis.get("design_system", {})
    design_tokens = design_system.get("design_tokens", {})
    
    # Map colors
    colors_dict = {}
    if "colors" in design_tokens:
        colors_data = design_tokens["colors"]
        if isinstance(colors_data, dict):
            for key, value in colors_data.items():
                if isinstance(value, str):
                    colors_dict[key] = value
                elif isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        colors_dict[f"{key}_{sub_key}"] = sub_value
    
    if analysis.get("extracted_colors"):
        colors_dict.update(analysis["extracted_colors"])
    
    # Map fonts
    fonts_dict = {}
    if "typography" in design_tokens:
        typography = design_tokens["typography"]
        if isinstance(typography, dict) and "fontFamily" in typography:
            font_family = typography["fontFamily"]
            if isinstance(font_family, dict):
                fonts_dict = font_family
            else:
                fonts_dict["primary"] = str(font_family)
    
    if analysis.get("extracted_typography"):
        fonts_dict.update(analysis["extracted_typography"])
    
    # Map spacing
    spacing_dict = {"md": 16}
    if "spacing" in design_tokens:
        spacing_dict = design_tokens["spacing"]
    
    # Map components
    components_dict = {}
    if "components" in design_system:
        components_dict = design_system["components"]
    
    if analysis.get("extracted_components"):
        components_dict.update(analysis["extracted_components"])
    
    design_data = {
        "colors": colors_dict,
        "fonts": fonts_dict,
        "spacing": spacing_dict,
        "components": components_dict,
        "layout": {
            "structure": analysis.get("metadata", {}),
            "grid": design_tokens.get("layout", {}).get("grid", {}) if "layout" in design_tokens else {}
        }
    }
    
    print(f"[OK] Parsed successfully")
    print(f"  - Colors: {len(design_data['colors'])}")
    print(f"  - Fonts: {len(design_data['fonts'])}")
    print(f"  - Components: {len(design_data['components'])}")
    
    # Step 2: Generate SDLC flow
    print("\n[2/4] Generating SDLC flow...")
    flow_generator = FlowGenerator()
    flow_text = flow_generator.generate_sdlc_flow(project_name, design_data)
    print(f"[OK] Generated flow ({len(flow_text)} characters)")
    
    # Step 3: Generate diagrams
    print("\n[3/4] Generating Figma-style diagrams...")
    figma_diagrams = generate_figma_style_diagrams(project_name, design_data)
    print(f"[OK] Generated {len(figma_diagrams)} diagrams")
    
    # Step 4: Generate PDF
    print("\n[4/4] Generating PDF...")
    pdf_service = PDFService()
    output_path = "test_complete_flow.pdf"
    
    pdf_service.generate_project_pdf(
        project_name,
        figma_link,
        design_data,
        flow_text,
        output_path,
        figma_diagrams
    )
    
    print(f"[OK] PDF generated: {output_path}")
    
    # Verify file exists
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"\n{'=' * 60}")
#!/usr/bin/env python3
"""
End-to-end test for PDF generation after fixing the parser
"""
import sys
import os
import asyncio

sys.path.append(os.getcwd())

from app.services.elite_figma_parser import EliteFigmaParser
from app.services.pdf_service import PDFService
from app.services.figma_style_generator import generate_figma_style_diagrams
from app.services.flow_generator import FlowGenerator

async def test_complete_flow():
    """Test the complete flow: parse -> generate flow -> generate PDF"""
    
    print("=" * 60)
    print("TESTING COMPLETE PDF GENERATION FLOW")
    print("=" * 60)
    
    # Test data
    project_name = "Test Healthcare Dashboard"
    figma_link = "https://www.figma.com/file/test123/healthcare"
    
    # Step 1: Parse Figma (with fallbacks)
    print("\n[1/4] Parsing Figma design...")
    parser = EliteFigmaParser()
    analysis = await parser.parse_figma_design(figma_link, project_name)
    
    # Extract metadata
    design_system = analysis.get("design_system", {})
    design_tokens = design_system.get("design_tokens", {})
    
    # Map colors
    colors_dict = {}
    if "colors" in design_tokens:
        colors_data = design_tokens["colors"]
        if isinstance(colors_data, dict):
            for key, value in colors_data.items():
                if isinstance(value, str):
                    colors_dict[key] = value
                elif isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        colors_dict[f"{key}_{sub_key}"] = sub_value
    
    if analysis.get("extracted_colors"):
        colors_dict.update(analysis["extracted_colors"])
    
    # Map fonts
    fonts_dict = {}
    if "typography" in design_tokens:
        typography = design_tokens["typography"]
        if isinstance(typography, dict) and "fontFamily" in typography:
            font_family = typography["fontFamily"]
            if isinstance(font_family, dict):
                fonts_dict = font_family
            else:
                fonts_dict["primary"] = str(font_family)
    
    if analysis.get("extracted_typography"):
        fonts_dict.update(analysis["extracted_typography"])
    
    # Map spacing
    spacing_dict = {"md": 16}
    if "spacing" in design_tokens:
        spacing_dict = design_tokens["spacing"]
    
    # Map components
    components_dict = {}
    if "components" in design_system:
        components_dict = design_system["components"]
    
    if analysis.get("extracted_components"):
        components_dict.update(analysis["extracted_components"])
    
    design_data = {
        "colors": colors_dict,
        "fonts": fonts_dict,
        "spacing": spacing_dict,
        "components": components_dict,
        "layout": {
            "structure": analysis.get("metadata", {}),
            "grid": design_tokens.get("layout", {}).get("grid", {}) if "layout" in design_tokens else {}
        }
    }
    
    print(f"[OK] Parsed successfully")
    print(f"  - Colors: {len(design_data['colors'])}")
    print(f"  - Fonts: {len(design_data['fonts'])}")
    print(f"  - Components: {len(design_data['components'])}")
    
    # Step 2: Generate SDLC flow
    print("\n[2/4] Generating SDLC flow...")
    flow_generator = FlowGenerator()
    flow_text = flow_generator.generate_sdlc_flow(project_name, design_data)
    print(f"[OK] Generated flow ({len(flow_text)} characters)")
    
    # Step 3: Generate diagrams
    print("\n[3/4] Generating Figma-style diagrams...")
    figma_diagrams = generate_figma_style_diagrams(project_name, design_data)
    print(f"[OK] Generated {len(figma_diagrams)} diagrams")
    
    # Step 4: Generate PDF
    print("\n[4/4] Generating PDF...")
    pdf_service = PDFService()
    output_path = "test_complete_flow.pdf"
    
    pdf_service.generate_project_pdf(
        project_name,
        figma_link,
        design_data,
        flow_text,
        output_path,
        figma_diagrams
    )
    
    print(f"[OK] PDF generated: {output_path}")
    
    # Verify file exists
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"\n{'=' * 60}")
        print(f"SUCCESS! PDF generated successfully")
        print(f"File: {output_path}")
        print(f"Size: {file_size:,} bytes")
        print(f"{'=' * 60}")
        return True
    else:
        print(f"\n[ERROR] PDF file not created")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_complete_flow())
    sys.exit(0 if result else 1)
