"""
Test Gemini Integration for Elite Diagram Generation
"""
import os
import sys
from app.services.gemini_diagram_service import GeminiDiagramService
from app.core.config import settings

def test_gemini_api_connectivity():
    """Test basic Gemini API connectivity"""
    print("=" * 60)
    print("TEST 1: Gemini API Connectivity")
    print("=" * 60)
    
    if not settings.gemini_api_key:
        print("❌ FAILED: GEMINI_API_KEY not set in environment")
        print("Please add your Gemini API key to .env file:")
        print("GEMINI_API_KEY=your_api_key_here")
        return False
    
    try:
        service = GeminiDiagramService()
        print("✅ SUCCESS: Gemini service initialized")
        print(f"Using model: gemini-2.0-flash-exp")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_diagram_generation():
    """Test elite diagram generation with Gemini"""
    print("\n" + "=" * 60)
    print("TEST 2: Elite Diagram Generation")
    print("=" * 60)
    
    # Mock Figma metadata
    signature = {
        'project_name': 'E-commerce Platform',
        'unique_hash': 'test123abc',
        'timestamp': 1234567890,
        'component_names': ['ProductCard', 'ShoppingCart', 'Checkout', 'UserProfile', 'Navigation'],
        'project_type': 'ecommerce',
        'complexity': 'high',
        'color_count': 5,
        'component_count': 5
    }
    
    metadata = {
        'colors': {
            'primary': '#4F46E5',
            'secondary': '#10B981',
            'accent': '#F59E0B',
            'background': '#F3F4F6',
            'text': '#1F2937'
        },
        'fonts': {
            'heading': {'family': 'Inter', 'weight': '700'},
            'body': {'family': 'Inter', 'weight': '400'}
        },
        'components': {
            'Home': ['ProductCard', 'CategoryGrid', 'FeaturedBanner'],
            'Cart': ['ShoppingCart', 'CartItem', 'CheckoutButton'],
            'Checkout': ['PaymentForm', 'ShippingForm', 'OrderSummary'],
            'Profile': ['UserProfile', 'OrderHistory', 'Settings']
        },
        'layout': {
            'structure': {
                'navigation_type': 'top-nav',
                'has_forms': True,
                'has_data_tables': True,
                'total_screens': 8
            }
        }
    }
    
    try:
        service = GeminiDiagramService()
        print("\n🔄 Generating diagrams with Gemini...")
        diagrams = service.generate_diagrams(signature, metadata)
        
        if diagrams:
            print(f"\n✅ SUCCESS: Generated {len(diagrams)} diagrams")
            print("\nDiagram Types:")
            for name, code in diagrams.items():
                print(f"\n  📊 {name}")
                print(f"     Length: {len(code)} characters")
                print(f"     Preview: {code[:100]}...")
            
            # Save diagrams to files for inspection
            print("\n💾 Saving diagrams to files...")
            for name, code in diagrams.items():
                filename = f"gemini_{name.lower().replace(' ', '_')}.mmd"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(code)
                print(f"   Saved: {filename}")
            
            return True
        else:
            print("❌ FAILED: No diagrams generated")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sdlc_generation():
    """Test SDLC documentation generation"""
    print("\n" + "=" * 60)
    print("TEST 3: SDLC Documentation Generation")
    print("=" * 60)
    
    project_name = "Healthcare Patient Portal"
    design_metadata = {
        'colors': {
            'primary': '#2563EB',
            'secondary': '#10B981',
            'background': '#FFFFFF'
        },
        'fonts': {
            'heading': 'Roboto',
            'body': 'Open Sans'
        },
        'components': {
            'Dashboard': ['AppointmentCard', 'HealthMetrics', 'Notifications'],
            'Appointments': ['Calendar', 'BookingForm', 'DoctorList'],
            'Records': ['MedicalHistory', 'LabResults', 'Prescriptions']
        },
        'layout': {
            'structure': {
                'raw_page_names': ['Dashboard', 'Appointments', 'Medical Records', 'Messages'],
                'raw_component_names': ['AppointmentCard', 'Calendar', 'HealthMetrics'],
                'navigation_type': 'sidebar',
                'has_forms': True,
                'has_data_tables': True,
                'total_screens': 12
            }
        }
    }
    
    try:
        service = GeminiDiagramService()
        print("\n🔄 Generating SDLC documentation...")
        sdlc = service.generate_sdlc_flow(project_name, design_metadata)
        
        if sdlc and len(sdlc) > 200:
            print(f"\n✅ SUCCESS: Generated SDLC documentation ({len(sdlc)} characters)")
            print("\nPreview:")
            print("-" * 60)
            print(sdlc[:500] + "...")
            print("-" * 60)
            
            # Save to file
            with open("gemini_sdlc_output.md", 'w', encoding='utf-8') as f:
                f.write(sdlc)
            print("\n💾 Saved to: gemini_sdlc_output.md")
            
            return True
        else:
            print("❌ FAILED: SDLC documentation too short or empty")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration_with_existing_system():
    """Test integration with diagram_generator.py"""
    print("\n" + "=" * 60)
    print("TEST 4: Integration with Existing System")
    print("=" * 60)
    
    try:
        from app.services.diagram_generator import generate_dynamic_diagrams
        
        project_name = "SaaS Analytics Dashboard"
        figma_link = "https://www.figma.com/file/test123/analytics"
        design_metadata = {
            'colors': {'primary': '#6366F1', 'secondary': '#8B5CF6'},
            'fonts': {'heading': 'Inter'},
            'components': {
                'Dashboard': ['MetricCard', 'Chart', 'Table'],
                'Reports': ['ReportBuilder', 'ExportButton']
            }
        }
        
        print("\n🔄 Testing full integration...")
        diagrams = generate_dynamic_diagrams(project_name, figma_link, design_metadata)
        
        if diagrams:
            print(f"✅ SUCCESS: Integration working, generated {len(diagrams)} diagrams")
            print("   Provider chain executed successfully")
            return True
        else:
            print("❌ FAILED: No diagrams generated through integration")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\nGEMINI INTEGRATION TEST SUITE")
    print("Testing Gemini 2.0 Flash Experimental for Elite Diagrams\n")
    
    results = []
    
    # Run tests
    results.append(("API Connectivity", test_gemini_api_connectivity()))
    
    if results[0][1]:  # Only continue if API is connected
        results.append(("Diagram Generation", test_diagram_generation()))
        results.append(("SDLC Generation", test_sdlc_generation()))
        results.append(("System Integration", test_integration_with_existing_system()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Gemini integration is ready.")
    else:
        print("\n⚠️  Some tests failed. Please review the errors above.")
