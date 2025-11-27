#!/usr/bin/env python3
"""
Test script for multi-LLM diagram and flow generation
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.diagram_generator import generate_dynamic_diagrams, setup_ollama
from app.services.flow_generator import FlowGenerator, setup_flow_generator_ollama

def test_diagram_generation():
    """Test diagram generation with multiple LLMs"""
    print("🔧 Testing Multi-LLM Diagram Generation...")
    
    # Test data
    project_name = "Healthcare Dashboard"
    figma_link = "https://figma.com/test-healthcare"
    design_metadata = {
        "colors": {
            "primary": "#2563eb",
            "secondary": "#10b981", 
            "accent": "#f59e0b"
        },
        "components": {
            "Dashboard": ["PatientCard", "VitalChart", "AppointmentList"],
            "Patients": ["PatientProfile", "MedicalHistory", "PrescriptionForm"],
            "Analytics": ["HealthMetrics", "TrendChart", "ReportGenerator"]
        },
        "fonts": {
            "primary": "Inter",
            "secondary": "Roboto"
        }
    }
    
    try:
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        print(f"✅ Generated {len(diagrams)} diagrams:")
        for title, content in diagrams.items():
            print(f"  📊 {title}: {len(content)} characters")
            if "PatientCard" in content or "Healthcare" in content:
                print(f"    ✅ Contains project-specific content")
            else:
                print(f"    ⚠️  Generic content detected")
        
        return True
        
    except Exception as e:
        print(f"❌ Diagram generation failed: {e}")
        return False

def test_flow_generation():
    """Test SDLC flow generation with multiple LLMs"""
    print("\n🔧 Testing Multi-LLM Flow Generation...")
    
    generator = FlowGenerator()
    
    # Test data
    project_name = "E-commerce Mobile App"
    design_metadata = {
        "colors": {
            "primary": "#6366f1",
            "secondary": "#ec4899",
            "neutral": "#6b7280"
        },
        "components": {
            "Home": ["ProductGrid", "SearchBar", "CategoryFilter"],
            "Product": ["ProductDetails", "ReviewSection", "AddToCart"],
            "Cart": ["CartItems", "CheckoutForm", "PaymentOptions"],
            "Profile": ["UserInfo", "OrderHistory", "Settings"]
        },
        "fonts": {
            "primary": "SF Pro Display"
        }
    }
    
    try:
        flow = generator.generate_sdlc_flow(project_name, design_metadata)
        
        print(f"✅ Generated SDLC flow: {len(flow)} characters")
        
        # Check for project-specific content
        if "E-commerce" in flow or "ProductGrid" in flow:
            print("    ✅ Contains project-specific content")
        else:
            print("    ⚠️  Generic content detected")
        
        # Check for comprehensive sections
        required_sections = ["Planning", "Development", "Testing", "Deployment"]
        found_sections = sum(1 for section in required_sections if section in flow)
        print(f"    📋 Found {found_sections}/{len(required_sections)} required sections")
        
        return True
        
    except Exception as e:
        print(f"❌ Flow generation failed: {e}")
        return False

def test_ollama_setup():
    """Test Ollama setup and availability"""
    print("\n🔧 Testing Ollama Setup...")
    
    try:
        diagram_setup = setup_ollama()
        flow_setup = setup_flow_generator_ollama()
        
        if diagram_setup:
            print("✅ Ollama diagram generator setup successful")
        else:
            print("⚠️  Ollama diagram generator setup failed")
        
        if flow_setup:
            print("✅ Ollama flow generator setup successful")
        else:
            print("⚠️  Ollama flow generator setup failed")
        
        return diagram_setup or flow_setup
        
    except Exception as e:
        print(f"❌ Ollama setup failed: {e}")
        return False

def test_unique_generation():
    """Test that multiple generations produce unique content"""
    print("\n🔧 Testing Content Uniqueness...")
    
    projects = [
        ("SaaS Dashboard", {"components": {"Analytics": ["MetricCard", "Chart"]}}),
        ("Mobile Banking", {"components": {"Accounts": ["AccountCard", "TransactionList"]}}),
        ("Social Media App", {"components": {"Feed": ["PostCard", "CommentSection"]}})
    ]
    
    results = []
    
    for project_name, metadata in projects:
        try:
            diagrams = generate_dynamic_diagrams(
                project_name, 
                f"https://figma.com/{project_name.lower().replace(' ', '-')}", 
                metadata
            )
            results.append((project_name, diagrams))
            print(f"✅ Generated diagrams for {project_name}")
        except Exception as e:
            print(f"❌ Failed to generate for {project_name}: {e}")
    
    # Check uniqueness
    if len(results) >= 2:
        diagram1 = results[0][1].get("System Architecture", "")
        diagram2 = results[1][1].get("System Architecture", "")
        
        if diagram1 != diagram2:
            print("✅ Generated diagrams are unique")
            return True
        else:
            print("❌ Generated diagrams are identical")
            return False
    
    return len(results) > 0

def main():
    """Run all tests"""
    print("🚀 Multi-LLM System Test Suite")
    print("=" * 50)
    
    tests = [
        ("Ollama Setup", test_ollama_setup),
        ("Diagram Generation", test_diagram_generation),
        ("Flow Generation", test_flow_generation),
        ("Content Uniqueness", test_unique_generation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! Multi-LLM system is working correctly.")
    elif passed > 0:
        print("⚠️  Some tests passed. System partially functional.")
    else:
        print("❌ All tests failed. System needs debugging.")

if __name__ == "__main__":
    main()