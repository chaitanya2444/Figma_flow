"""
Unified PDF Generator Service
Generates comprehensive Frontend & Backend documentation from Figma inputs.
"""
import json
import os
import asyncio
from typing import Dict, Any, Optional

from app.services.elite_figma_parser import EliteFigmaParser
from app.services.diagram_generator import generate_dynamic_diagrams
from app.services.flow_generator import FlowGenerator
from app.services.pdf_service import PDFService
from app.core.config import settings

class UnifiedPDFGenerator:
    def __init__(self):
        self.parser = EliteFigmaParser()
        self.pdf_service = PDFService()
        self.flow_generator = FlowGenerator()

    async def generate(
        self, 
        figma_link: str, 
        figma_token: Optional[str] = None, 
        json_report: Optional[Dict[str, Any]] = None,
        output_filename: str = "unified_report.pdf"
    ) -> str:
        """
        Generate a unified PDF report from Figma inputs.
        
        Args:
            figma_link: URL to the Figma file
            figma_token: Optional Figma Access Token (overrides env var)
            json_report: Optional pre-extracted JSON report (prioritized if provided)
            output_filename: Name of the output PDF file
            
        Returns:
            Path to the generated PDF
        """
        print(f"Starting Unified PDF Generation for: {figma_link}")
        
        # 1. Configuration Override
        if figma_token:
            settings.figma_access_token = figma_token
            # Update parser's token if it was initialized with the old one
            self.parser.figma_token = figma_token

        # 2. Data Acquisition (Priority: JSON Report > Figma API > LLM Analysis)
        design_data = {}
        project_name = "Project"

        if json_report:
            print("Using provided JSON Report")
            # Adapt JSON report to internal structure
            design_data = self._adapt_json_report(json_report, figma_link)
            project_name = json_report.get("figmaFile", {}).get("name", "Project")
        else:
            print("Fetching data from Figma/LLM...")
            # Extract project name from link or use default
            # In a real app, we might fetch metadata first to get the name
            project_name = "Figma Project" 
            design_data = await self.parser.parse_figma_design(figma_link, project_name)

        # 3. Enhance Metadata for Downstream Services
        design_metadata = self._prepare_metadata(design_data)
        
        # 4. Generate Backend Architecture (Diagrams)
        print("Generating Backend Architecture...")
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        # 5. Generate SDLC & Frontend Flows
        print("Generating SDLC & Frontend Flows...")
        sdlc_doc = self.flow_generator.generate_sdlc_flow(project_name, design_metadata)
        
        # 6. Generate PDF
        print("Compiling PDF...")
        output_path = self.pdf_service.generate_project_pdf(
            project_name=project_name,
            figma_link=figma_link,
            design_metadata=design_metadata,
            flow_text=sdlc_doc,
            output_path=output_filename,
            figma_diagrams=diagrams
        )
        
        print(f"Success! Report generated at: {output_path}")
        return output_path

    def _adapt_json_report(self, report: Dict[str, Any], link: str) -> Dict[str, Any]:
        """Adapt external JSON report format to internal EliteFigmaParser structure"""
        
        # Extract Design Tokens
        tokens = report.get("tokensExport", {})
        colors = {}
        if "colors" in tokens:
            for name, data in tokens["colors"].items():
                val = data.get("value") if isinstance(data, dict) else data
                colors[name] = val

        fonts = {}
        if "typography" in tokens:
            for name, data in tokens["typography"].items():
                fonts[name] = data

        # Extract Components
        components = {}
        structure = report.get("structure", {})
        if "pages" in structure:
            for page in structure["pages"]:
                page_name = page.get("name", "Page")
                comps = []
                # Look for components in frames
                if "frames" in page:
                    for frame in page["frames"]:
                        if "componentsUsed" in frame:
                            comps.extend(frame["componentsUsed"])
                components[page_name] = list(set(comps)) # Unique

        return {
            "project_name": report.get("figmaFile", {}).get("name", "Project"),
            "figma_link": link,
            "extracted_colors": colors,
            "extracted_typography": fonts,
            "extracted_components": components,
            "pages": [p.get("name") for p in structure.get("pages", [])],
            "metadata": {
                "extraction_method": "provided_json_report",
                "color_count": len(colors),
                "component_count": sum(len(c) for c in components.values())
            }
        }

    def _prepare_metadata(self, design_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert parser output to standardized metadata for generator services"""
        return {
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
