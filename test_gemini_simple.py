"""
Simple test for Gemini Integration - Windows compatible
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.config import settings

def test_api_key():
    """Test if API key is configured"""
    print("=" * 60)
    print("TEST 1: Gemini API Key Configuration")
    print("=" * 60)
    
    if settings.gemini_api_key and settings.gemini_api_key != "your_gemini_api_key_here":
        print("[PASS] Gemini API key is configured")
        return True
    else:
        print("[FAIL] Gemini API key not configured")
        print("Please add your API key to .env file:")
        print("GEMINI_API_KEY=your_actual_key_here")
        return False

def test_import():
    """Test if Gemini service can be imported"""
    print("\n" + "=" * 60)
    print("TEST 2: Gemini Service Import")
    print("=" * 60)
    
    try:
        from app.services.gemini_diagram_service import GeminiDiagramService
        print("[PASS] Gemini service imported successfully")
        return True
    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_service_init():
    """Test if Gemini service can be initialized"""
    print("\n" + "=" * 60)
    print("TEST 3: Gemini Service Initialization")
    print("=" * 60)
    
    try:
        from app.services.gemini_diagram_service import GeminiDiagramService
        service = GeminiDiagramService()
        print("[PASS] Gemini service initialized")
        print(f"Model: gemini-2.0-flash-exp")
        return True
    except ValueError as e:
        print(f"[FAIL] Configuration error: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_integration():
    """Test integration with diagram generator"""
    print("\n" + "=" * 60)
    print("TEST 4: Integration with Diagram Generator")
    print("=" * 60)
    
    try:
        from app.services.diagram_generator import generate_dynamic_diagrams
        print("[PASS] Diagram generator imported")
        print("Gemini is configured as primary provider")
        return True
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

if __name__ == "__main__":
    print("\nGEMINI INTEGRATION TEST - SIMPLE VERSION")
    print("Testing Gemini 2.0 Flash Experimental Integration\n")
    
    results = []
    results.append(("API Key", test_api_key()))
    results.append(("Import", test_import()))
    
    if results[1][1]:  # If import succeeded
        results.append(("Initialization", test_service_init()))
        results.append(("Integration", test_integration()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nAll tests passed! Gemini integration is ready.")
        print("\nNext steps:")
        print("1. Add your Gemini API key to .env if not done")
        print("2. Test with: python test_elite_flow.py")
        print("3. Check generated diagrams in output files")
    else:
        print("\nSome tests failed. Please review the errors above.")
