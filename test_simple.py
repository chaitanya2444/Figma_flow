#!/usr/bin/env python3
"""
Simple test for multi-LLM system
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    try:
        from app.services.diagram_generator import generate_dynamic_diagrams
        from app.services.flow_generator import FlowGenerator
        print("SUCCESS: All modules imported successfully")
        return True
    except Exception as e:
        print(f"FAILED: Import error - {e}")
        return False

def test_diagram_generation():
    """Test basic diagram generation"""
    try:
        from app.services.diagram_generator import generate_dynamic_diagrams
        
        project_name = "Test Healthcare App"
        figma_link = "https://figma.com/test"
        design_metadata = {
            "colors": {"primary": "#2563eb", "secondary": "#10b981"},
            "components": {
                "Dashboard": ["PatientCard", "VitalChart"],
                "Patients": ["PatientProfile", "MedicalHistory"]
            },
            "fonts": {"primary": "Inter"}
        }
        
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        if diagrams and len(diagrams) > 0:
            print(f"SUCCESS: Generated {len(diagrams)} diagrams")
            for title, content in diagrams.items():
                print(f"  - {title}: {len(content)} characters")
            return True
        else:
            print("FAILED: No diagrams generated")
            return False
            
    except Exception as e:
        print(f"FAILED: Diagram generation error - {e}")
        return False

def test_flow_generation():
    """Test SDLC flow generation"""
    try:
        from app.services.flow_generator import FlowGenerator
        
        generator = FlowGenerator()
        project_name = "Test E-commerce App"
        design_metadata = {
            "colors": {"primary": "#6366f1", "secondary": "#ec4899"},
            "components": {
                "Home": ["ProductGrid", "SearchBar"],
                "Product": ["ProductDetails", "ReviewSection"]
            },
            "fonts": {"primary": "SF Pro Display"}
        }
        
        flow = generator.generate_sdlc_flow(project_name, design_metadata)
        
        if flow and len(flow) > 100:
            print(f"SUCCESS: Generated SDLC flow ({len(flow)} characters)")
            return True
        else:
            print("FAILED: No flow generated or too short")
            return False
            
    except Exception as e:
        print(f"FAILED: Flow generation error - {e}")
        return False

def main():
    """Run simple tests"""
    print("Multi-LLM System Test Suite")
    print("=" * 40)
    
    tests = [
        ("Module Imports", test_imports),
        ("Diagram Generation", test_diagram_generation),
        ("Flow Generation", test_flow_generation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"CRASHED: {test_name} - {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  {status}: {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("All tests passed! Multi-LLM system working.")
    elif passed > 0:
        print("Some tests passed. System partially functional.")
    else:
        print("All tests failed. System needs debugging.")

if __name__ == "__main__":
    main()