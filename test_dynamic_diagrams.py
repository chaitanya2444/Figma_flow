#!/usr/bin/env python3
"""
Test dynamic diagram generation
"""
from app.services.diagram_generator import generate_dynamic_diagrams

def test_dynamic_diagrams():
    """Test LLM-powered diagram generation"""
    
    # Mock Figma design data
    project_name = "Healthcare Dashboard"
    figma_link = "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard"
    design_metadata = {
        "colors": {
            "primary": "#2563EB",
            "secondary": "#10B981", 
            "accent": "#F59E0B",
            "background": "#F8FAFC"
        },
        "components": {
            "buttons": ["primary", "secondary", "ghost"],
            "cards": ["patient-card", "stats-card", "chart-card"],
            "navigation": ["sidebar", "topbar", "breadcrumb"]
        },
        "fonts": {
            "primary": "Inter",
            "secondary": "Roboto"
        }
    }
    
    print("Generating dynamic diagrams...")
    diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
    
    print(f"Generated {len(diagrams)} diagrams:")
    for name, code in diagrams.items():
        print(f"\n{name}:")
        print(f"Length: {len(code)} characters")
        print(f"Preview: {code[:100]}...")

if __name__ == "__main__":
    test_dynamic_diagrams()