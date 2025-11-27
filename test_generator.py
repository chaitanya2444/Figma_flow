#!/usr/bin/env python3
"""
Test the standalone Figma PDF generator
"""
from figma_pdf_generator import FigmaPDFGenerator

def test_generator():
    """Test the PDF generator with sample Figma URLs"""
    
    generator = FigmaPDFGenerator()
    
    # Test URLs
    test_urls = [
        "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard",
        "https://www.figma.com/file/xyz/sample-design"
    ]
    
    for url in test_urls:
        print(f"\nTesting: {url}")
        try:
            pdf_file = generator.create_pdf(url)
            print(f"Success: {pdf_file}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_generator()