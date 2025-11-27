#!/usr/bin/env python3
"""
Test script to verify Mermaid diagram generation works
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.pdf_service import PDFService

def test_mermaid_generation():
    print("🧪 Testing Mermaid Diagram Generation...")
    
    # Create PDF service
    pdf_service = PDFService()
    
    # Test Mermaid rendering
    mermaid_code = """
    graph TD
        A[Client / Browser<br/>React + Tailwind] -->|HTTPS| B[FastAPI Backend<br/>Python + Uvicorn]
        B --> C[(PostgreSQL<br/>Database)]
        B --> D[Background Tasks<br/>Figma Parser + LLM]
        D --> E[Generated PDF + Flow]
        style A fill:#007AFF,stroke:#fff,color:#fff
        style B fill:#5856D6,stroke:#fff,color:#fff
        style C fill:#34C759,stroke:#fff,color:#fff
    """
    
    print("📊 Rendering System Architecture diagram...")
    img_path = pdf_service._render_mermaid_diagram(mermaid_code)
    
    if img_path:
        print(f"✅ SUCCESS! Diagram saved to: {img_path}")
        print("🎉 Mermaid rendering is working perfectly!")
        
        # Test PDF generation
        print("\n📄 Testing full PDF generation...")
        try:
            pdf_path = pdf_service.generate_project_pdf(
                project_name="Test Project",
                figma_link="https://www.figma.com/test",
                design_metadata={
                    "colors": {"primary": "#007AFF", "secondary": "#5856D6"},
                    "fonts": {"primary": "Inter", "secondary": "Roboto"},
                    "spacing": {"sm": "8", "md": "16", "lg": "24"},
                    "components": {"buttons": ["primary", "secondary"], "cards": ["basic", "elevated"]}
                },
                flow_text="# Test SDLC Flow\n\n## Planning Phase\n- Requirements gathering\n- Design mockups\n\n## Development Phase\n- Frontend development\n- Backend API\n- Database setup",
                output_path="./test_output.pdf"
            )
            print(f"✅ PDF generated successfully: {pdf_path}")
            print("🚀 Your PDF now contains REAL Mermaid diagrams!")
            
        except Exception as e:
            print(f"❌ PDF generation failed: {e}")
    else:
        print("❌ FAILED! Mermaid rendering not working")
        print("Check your internet connection - using mermaid.ink API")

if __name__ == "__main__":
    test_mermaid_generation()