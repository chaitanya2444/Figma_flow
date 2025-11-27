import os
import sys
from app.services.diagram_generator import generate_dynamic_diagrams
from app.core.config import settings

def test_openrouter_integration():
    """Test OpenRouter diagram generation"""
    print("Testing OpenRouter Integration...")
    
    # Check if API key is set
    if not settings.openrouter_api_key:
        print("WARNING: OPENROUTER_API_KEY not set. Skipping test.")
        return

    # Mock data
    project_name = "Epic E-commerce Platform"
    figma_link = "https://www.figma.com/file/123/epic-shop"
    design_metadata = {
        "components": {
            "ProductCard": ["Image", "Title", "Price", "AddToCart"],
            "Checkout": ["Form", "Payment", "Summary"],
            "Navigation": ["Menu", "Search", "Cart"]
        },
        "colors": {"primary": "#FF5733", "secondary": "#33FF57"}
    }
    
    try:
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        if diagrams:
            print("\n[SUCCESS] Successfully generated diagrams!")
            for name, code in diagrams.items():
                print(f"\n--- {name} ---")
                print(code[:200] + "...")
        else:
            print("\n[FAILED] Failed to generate diagrams.")
            
    except Exception as e:
        print(f"\n[ERROR] Error during generation: {e}")

if __name__ == "__main__":
    test_openrouter_integration()
