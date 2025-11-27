import sys
import os

# Add current directory to path so we can import app
sys.path.append(os.getcwd())

from app.services.pdf_service import PDFService

def test_pdf_generation():
    service = PDFService()
    
    project_name = "Test Project"
    figma_link = "https://figma.com/file/test"
    design_metadata = {
        "colors": {"primary": "#FF0000"},
        "fonts": {"primary": "Arial"},
        "spacing": {"sm": "8"},
        "components": {"button": ["primary", "secondary"]}
    }
    flow_text = "# Test Flow\n\nThis is a test flow."
    output_path = "debug_output.pdf"
    
    try:
        print("Starting PDF generation...")
        service.generate_project_pdf(
            project_name, 
            figma_link, 
            design_metadata, 
            flow_text, 
            output_path
        )
        print(f"PDF generated at {output_path}")
    except Exception as e:
        print(f"Error generating PDF: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_pdf_generation()
