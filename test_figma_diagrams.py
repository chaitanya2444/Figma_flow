#!/usr/bin/env python3
"""
Test Figma-style diagram generation
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.figma_style_generator import generate_figma_style_diagrams

def test_figma_diagrams():
    """Test Figma-style diagram generation"""
    
    print("Testing Figma-Style Diagram Generation")
    print("=" * 50)
    
    # Test data
    project_name = "Healthcare Dashboard Pro"
    design_data = {
        "components": {
            "Dashboard": ["PatientCard", "VitalChart", "AppointmentList"],
            "Patients": ["PatientProfile", "MedicalHistory", "PrescriptionForm"],
            "Analytics": ["HealthMetrics", "TrendChart", "ReportGenerator"]
        },
        "colors": {
            "primary": "#2563eb",
            "secondary": "#10b981",
            "accent": "#f59e0b"
        },
        "user_journey": {
            "login": "Authentication flow",
            "dashboard": "Main overview",
            "patients": "Patient management"
        },
        "entities": {
            "users": "User management",
            "patients": "Patient data",
            "appointments": "Scheduling"
        }
    }
    
    try:
        diagrams = generate_figma_style_diagrams(project_name, design_data)
        
        print(f"Generated {len(diagrams)} Figma-style diagrams:")
        
        for title, content in diagrams.items():
            print(f"\n{title}:")
            print(f"  Length: {len(content)} characters")
            print(f"  Contains Figma styling: {'classDef' in content}")
            print(f"  Contains emojis: {any(ord(c) > 127 for c in content)}")
            print(f"  Contains project name: {project_name in content}")
        
        # Save diagrams to files for inspection
        for title, content in diagrams.items():
            filename = f"figma_{title.lower().replace(' ', '_')}.mmd"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  Saved: {filename}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    success = test_figma_diagrams()
    print(f"\nResult: {'SUCCESS' if success else 'FAILED'}")