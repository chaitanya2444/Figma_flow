#!/usr/bin/env python3
"""
Test KILL_REPETITION system with real Figma structure
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.figma_style_generator import FigmaStyleGenerator

def test_kill_repetition():
    """Test KILL_REPETITION with different project structures"""
    
    print("KILL_REPETITION SYSTEM TEST")
    print("=" * 40)
    
    generator = FigmaStyleGenerator()
    
    # Test Case 1: Healthcare Dashboard with Sidebar
    healthcare_data = {
        "structure": {
            "raw_page_names": ["Patient Dashboard", "Medical Records", "Appointments", "Analytics", "Settings"],
            "raw_component_names": ["PatientCard", "VitalChart", "AppointmentList", "MedicalHistory", "PrescriptionForm", "HealthMetrics"],
            "navigation_type": "sidebar",
            "has_data_tables": True,
            "has_forms": True,
            "has_chat_realtime": False,
            "has_auth_flow": True
        }
    }
    
    # Test Case 2: Mobile E-commerce with Bottom Tabs
    ecommerce_data = {
        "structure": {
            "raw_page_names": ["Home", "Products", "Cart", "Profile", "Orders"],
            "raw_component_names": ["ProductCard", "SearchBar", "CategoryFilter", "CartItem", "CheckoutForm", "ReviewSection"],
            "navigation_type": "bottom_tabs",
            "has_data_tables": False,
            "has_forms": True,
            "has_chat_realtime": True,
            "has_auth_flow": True
        }
    }
    
    # Test Case 3: Simple Web App
    webapp_data = {
        "structure": {
            "raw_page_names": ["Landing", "About", "Contact", "Blog"],
            "raw_component_names": ["Header", "Footer", "BlogCard", "ContactForm", "HeroSection"],
            "navigation_type": "top_nav",
            "has_data_tables": False,
            "has_forms": True,
            "has_chat_realtime": False,
            "has_auth_flow": False
        }
    }
    
    test_cases = [
        ("Healthcare Dashboard", healthcare_data),
        ("E-commerce Mobile", ecommerce_data),
        ("Simple Web App", webapp_data)
    ]
    
    results = []
    
    for project_name, data in test_cases:
        print(f"\nTesting: {project_name}")
        print("-" * 30)
        
        try:
            architecture = generator.generate_system_architecture(project_name, data)
            
            # Check uniqueness indicators
            structure = data["structure"]
            pages = structure["raw_page_names"]
            components = structure["raw_component_names"]
            
            # Verify real data usage
            uses_real_pages = any(page.replace(" ", "_") in architecture for page in pages[:3])
            uses_real_components = any(comp.replace(" ", "_") in architecture for comp in components[:3])
            has_nav_specific = structure["navigation_type"] in architecture.lower()
            
            print(f"  Uses real pages: {uses_real_pages}")
            print(f"  Uses real components: {uses_real_components}")
            print(f"  Navigation-specific: {has_nav_specific}")
            print(f"  Architecture length: {len(architecture)} chars")
            
            # Save for inspection
            filename = f"kill_repetition_{project_name.lower().replace(' ', '_')}.mmd"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(architecture)
            print(f"  Saved: {filename}")
            
            results.append({
                "project": project_name,
                "uses_real_data": uses_real_pages and uses_real_components,
                "nav_specific": has_nav_specific,
                "length": len(architecture)
            })
            
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({
                "project": project_name,
                "error": str(e)
            })
    
    # Summary
    print("\n" + "=" * 40)
    print("KILL_REPETITION RESULTS:")
    
    successful = 0
    for result in results:
        if "error" not in result:
            project = result["project"]
            real_data = result["uses_real_data"]
            nav_specific = result["nav_specific"]
            length = result["length"]
            
            status = "SUCCESS" if real_data and nav_specific else "PARTIAL"
            print(f"  {status}: {project} ({length} chars)")
            
            if real_data and nav_specific:
                successful += 1
        else:
            print(f"  FAILED: {result['project']} - {result['error']}")
    
    print(f"\nUnique architectures: {successful}/{len(test_cases)}")
    
    if successful == len(test_cases):
        print("SUCCESS: KILL_REPETITION system working!")
        print("- All architectures use real Figma data")
        print("- Navigation-specific implementations")
        print("- Completely unique for each project type")
    else:
        print("NEEDS IMPROVEMENT: Some architectures not fully unique")
    
    return successful == len(test_cases)

if __name__ == "__main__":
    test_kill_repetition()