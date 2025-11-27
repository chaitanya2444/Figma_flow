from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Dict, Any
import os
import tempfile
import base64
import urllib.parse
from datetime import datetime
import requests
from PIL import Image as PILImage
import io
import openai
from app.core.config import settings
from app.services.diagram_generator import generate_dynamic_diagrams

class PDFService:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        # Custom styles will be setup per document generation to support dynamic colors
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key

    def _setup_custom_styles(self, primary_color='#007AFF'):
        """Setup custom PDF styles with dynamic primary color"""
        # Reset styles to base to avoid duplicate additions if reused
        self.styles = getSampleStyleSheet()
        
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor(primary_color)
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=HexColor('#333333')
        ))

    def generate_project_pdf(
        self, 
        project_name: str, 
        figma_link: str,
        design_metadata: Dict[str, Any], 
        flow_text: str,
        output_path: str,
        figma_diagrams: Dict[str, str] = None
    ) -> str:
        """Generate comprehensive project PDF"""
        
        # Extract primary color for styling
        primary_color = '#007AFF' # Default
        if design_metadata and 'colors' in design_metadata:
            colors = design_metadata['colors']
            # Try to find a primary color
            for name, code in colors.items():
                if 'primary' in name.lower() or 'brand' in name.lower() or 'main' in name.lower():
                    primary_color = code
                    break
            # If no semantic name found, take the first one
            if primary_color == '#007AFF' and colors:
                primary_color = list(colors.values())[0]
        
        # Setup styles with dynamic color
        self._setup_custom_styles(primary_color)
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []

        # Cover Page
        story.extend(self._create_cover_page(project_name, figma_link))
        story.append(PageBreak())

        # Design Metadata Section
        story.extend(self._create_design_section(design_metadata))
        story.append(PageBreak())

        # SDLC Flow Section
        story.extend(self._create_flow_section(flow_text))
        story.append(PageBreak())

        # Architecture Diagram Section
        story.extend(self._create_architecture_section(project_name, figma_link, design_metadata, figma_diagrams))

        doc.build(story)
        return output_path

    def _create_cover_page(self, project_name: str, figma_link: str) -> list:
        """Create PDF cover page"""
        story = []
        
        # Title
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph(f"{project_name}", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.5*inch))
        
        # Subtitle
        story.append(Paragraph("AI-Driven SDLC Documentation", self.styles['Heading2']))
        story.append(Spacer(1, 1*inch))
        
        # Figma Link
        figma_para = f'<a href="{figma_link}" color="blue">View Figma Design</a>'
        story.append(Paragraph(f"<b>Figma Design:</b><br/>{figma_para}", self.styles['Normal']))
        story.append(Spacer(1, 0.5*inch))
        
        # Generation Date
        date_str = datetime.now().strftime("%B %d, %Y")
        story.append(Paragraph(f"<b>Generated:</b> {date_str}", self.styles['Normal']))
        
        return story

    def _create_design_section(self, metadata: Dict[str, Any]) -> list:
        """Create design metadata section"""
        story = []
        
        story.append(Paragraph("Design System Analysis", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))

        # Colors
        colors = metadata.get('colors', {})
        story.append(Paragraph("Color Palette", self.styles['CustomHeading']))
        if len(colors) == 0:
            story.append(Paragraph("<i>Extraction failed—check logs</i>", self.styles['Normal']))
        else:
            for name, color in colors.items():
                story.append(Paragraph(f"<b>{name.title()}:</b> {color}", self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))

        # Typography
        fonts = metadata.get('fonts', {})
        story.append(Paragraph("Typography", self.styles['CustomHeading']))
        story.append(Paragraph(f"<b>Primary Font:</b> {fonts.get('primary', 'N/A')}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Secondary Font:</b> {fonts.get('secondary', 'N/A')}", self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))

        # Spacing
        spacing = metadata.get('spacing', {})
        story.append(Paragraph("Spacing System", self.styles['CustomHeading']))
        for size, value in spacing.items():
            story.append(Paragraph(f"<b>{size.upper()}:</b> {value}px", self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))

        # Components
        components = metadata.get('components', {})
        story.append(Paragraph("Component Library", self.styles['CustomHeading']))
        for comp_type, variants in components.items():
            if isinstance(variants, list):
                story.append(Paragraph(f"<b>{comp_type.title()}:</b> {', '.join(variants)}", self.styles['Normal']))

        return story

    def _create_flow_section(self, flow_text: str) -> list:
        """Create SDLC flow section"""
        story = []
        
        story.append(Paragraph("SDLC Flow Documentation", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))

        # Convert markdown-like text to PDF paragraphs
        lines = flow_text.split('\n')
        for line in lines:
            if line.startswith('# '):
                story.append(Paragraph(line[2:], self.styles['CustomTitle']))
            elif line.startswith('## '):
                story.append(Paragraph(line[3:], self.styles['CustomHeading']))
            elif line.startswith('### '):
                story.append(Paragraph(line[4:], self.styles['Heading3']))
            elif line.strip().startswith('- '):
                story.append(Paragraph(f"• {line.strip()[2:]}", self.styles['Normal']))
            elif line.strip():
                story.append(Paragraph(line, self.styles['Normal']))
            else:
                story.append(Spacer(1, 0.1*inch))

        return story

    def _render_mermaid_diagram(self, mermaid_code: str) -> str:
        """Render Mermaid diagram using mermaid.ink API and return file path"""
        try:
            # Encode mermaid code for URL
            encoded_code = base64.b64encode(mermaid_code.encode('utf-8')).decode('ascii')
            
            # Use mermaid.ink API to get PNG
            url = f"https://mermaid.ink/img/{encoded_code}"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                f.write(response.content)
                return f.name
                
        except Exception as e:
            print(f"Mermaid rendering failed: {e}")
            return None
    
    def _create_architecture_section(self, project_name: str, figma_link: str, design_metadata: Dict[str, Any], figma_diagrams: Dict[str, str] = None) -> list:
        """Create architecture diagram section with LLM-generated Mermaid diagrams"""
        story = []
        
        story.append(Paragraph("System Architecture", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Use Figma-style diagrams if provided, otherwise generate dynamic ones
        if figma_diagrams:
            diagrams = figma_diagrams
        else:
            diagrams = self._generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        for diagram_name, mermaid_code in diagrams.items():
            if mermaid_code:
                img_path = self._render_mermaid_diagram(mermaid_code)
                if img_path:
                    story.append(Paragraph(diagram_name, self.styles['CustomHeading']))
                    story.append(Image(img_path, width=5*inch, height=3.5*inch))
                    story.append(Spacer(1, 0.3*inch))
        
        return story
    
    def _generate_dynamic_diagrams(self, project_name: str, figma_link: str, design_metadata: Dict[str, Any]) -> Dict[str, str]:
        """Generate dynamic diagrams based on Figma analysis"""
        return generate_dynamic_diagrams(project_name, figma_link, design_metadata)
    