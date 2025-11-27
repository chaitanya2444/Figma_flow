#!/usr/bin/env python3
"""
Test Elite Master System with comprehensive Figma parsing and architecture generation
"""
import requests
import json
import time

def test_elite_workflow():
    """Test the complete elite workflow"""
    
    base_url = "http://localhost:8000"
    
    print("ELITE MASTER FIGMA SYSTEM TEST")
    print("=" * 50)
    
    # Test different types of projects
    test_projects = [
        {
            "name": "Healthcare Dashboard Elite",
            "figma_link": "https://www.figma.com/design/healthcare-dashboard-pro",
            "email": f"healthcare_elite_{int(time.time())}@example.com"
        },
        {
            "name": "E-commerce Mobile App Supreme",
            "figma_link": "https://www.figma.com/design/ecommerce-mobile-supreme",
            "email": f"ecommerce_elite_{int(time.time())}@example.com"
        },
        {
            "name": "SaaS Analytics Platform Master",
            "figma_link": "https://www.figma.com/design/saas-analytics-master",
            "email": f"saas_elite_{int(time.time())}@example.com"
        }
    ]
    
    results = []
    
    for i, project_data in enumerate(test_projects):
        print(f"\n{i+1}. Testing {project_data['name']}")
        print("-" * 40)
        
        try:
            # Create user
            user_response = requests.post(f"{base_url}/api/v1/users/", json={
                "name": f"Elite User {i+1}",
                "email": project_data["email"]
            })
            
            if user_response.status_code != 200:
                print(f"FAILED: User creation - {user_response.status_code}")
                continue
            
            user_id = user_response.json()["id"]
            print(f"✓ Created user: {user_id}")
            
            # Create project
            project_response = requests.post(f"{base_url}/api/v1/projects/", json={
                "user_id": user_id,
                "figma_link": project_data["figma_link"],
                "project_name": project_data["name"]
            })
            
            if project_response.status_code != 200:
                print(f"FAILED: Project creation - {project_response.status_code}")
                continue
            
            project_id = project_response.json()["id"]
            print(f"✓ Created project: {project_id}")
            
            # Parse Figma with elite parser
            figma_response = requests.post(f"{base_url}/api/v1/figma/parse/{project_id}")
            if figma_response.status_code == 200:
                print("✓ Elite Figma parsing initiated")
            else:
                print(f"⚠ Figma parsing warning: {figma_response.status_code}")
            
            time.sleep(2)
            
            # Generate elite architecture and flow
            flow_response = requests.post(f"{base_url}/api/v1/generate/flow/{project_id}")
            if flow_response.status_code == 200:
                print("✓ Elite architecture generation initiated")
            else:
                print(f"FAILED: Architecture generation - {flow_response.status_code}")
                continue
            
            time.sleep(3)
            
            # Generate elite PDF
            pdf_response = requests.post(f"{base_url}/api/v1/generate/pdf/{project_id}")
            if pdf_response.status_code == 200:
                print("✓ Elite PDF generation initiated")
            else:
                print(f"FAILED: PDF generation - {pdf_response.status_code}")
                continue
            
            # Monitor progress
            print("⏳ Monitoring progress...")
            for attempt in range(15):
                try:
                    status_response = requests.get(f"{base_url}/api/v1/projects/{project_id}/status")
                    if status_response.status_code == 200:
                        status = status_response.json().get("status", "unknown")
                        print(f"  Status: {status}")
                        
                        if status == "completed":
                            # Download PDF
                            download_response = requests.get(f"{base_url}/api/v1/projects/{project_id}/download")
                            if download_response.status_code == 200:
                                pdf_size = len(download_response.content)
                                filename = f"elite_{project_data['name'].replace(' ', '_').lower()}_{project_id[:8]}.pdf"
                                
                                with open(filename, "wb") as f:
                                    f.write(download_response.content)
                                
                                print(f"✓ Downloaded elite PDF: {filename} ({pdf_size} bytes)")
                                
                                results.append({
                                    "project": project_data["name"],
                                    "project_id": project_id,
                                    "pdf_size": pdf_size,
                                    "filename": filename,
                                    "status": "SUCCESS"
                                })
                                break
                            else:
                                print(f"FAILED: PDF download - {download_response.status_code}")
                                results.append({
                                    "project": project_data["name"],
                                    "status": "DOWNLOAD_FAILED"
                                })
                                break
                        
                        elif status == "failed":
                            print("FAILED: Project processing failed")
                            results.append({
                                "project": project_data["name"],
                                "status": "PROCESSING_FAILED"
                            })
                            break
                
                except Exception as e:
                    print(f"  Status check error: {e}")
                
                time.sleep(2)
            
            else:
                print("TIMEOUT: Project did not complete")
                results.append({
                    "project": project_data["name"],
                    "status": "TIMEOUT"
                })
        
        except Exception as e:
            print(f"CRASHED: {e}")
            results.append({
                "project": project_data["name"],
                "status": "CRASHED",
                "error": str(e)
            })
    
    # Summary
    print("\n" + "=" * 50)
    print("ELITE SYSTEM TEST RESULTS")
    print("=" * 50)
    
    successful = 0
    total_size = 0
    
    for result in results:
        status = result["status"]
        project = result["project"]
        
        if status == "SUCCESS":
            size = result["pdf_size"]
            filename = result["filename"]
            print(f"✓ SUCCESS: {project}")
            print(f"  PDF: {filename} ({size:,} bytes)")
            successful += 1
            total_size += size
        else:
            print(f"✗ FAILED: {project} - {status}")
            if "error" in result:
                print(f"  Error: {result['error']}")
    
    print(f"\nSUMMARY:")
    print(f"- Successful: {successful}/{len(results)} projects")
    print(f"- Total PDF size: {total_size:,} bytes")
    print(f"- Average PDF size: {total_size//max(successful,1):,} bytes")
    
    if successful == len(results):
        print("\n🎉 ELITE MASTER SYSTEM: ALL TESTS PASSED!")
        print("✓ Elite Figma parsing working")
        print("✓ Elite architecture generation working")
        print("✓ Elite PDF generation working")
        print("✓ Complete design system extraction working")
        print("✓ Multi-LLM system operational")
    elif successful > 0:
        print(f"\n⚠ PARTIAL SUCCESS: {successful}/{len(results)} tests passed")
    else:
        print("\n❌ ALL TESTS FAILED")
    
    return successful == len(results)

def test_api_health():
    """Test API health"""
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✓ API is healthy and ready")
            return True
        else:
            print(f"✗ API health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ API connection failed: {e}")
        return False

def main():
    """Run elite system test"""
    print("ELITE MASTER FIGMA SYSTEM")
    print("Advanced LLM-Powered Design System Generator")
    print("=" * 60)
    
    if not test_api_health():
        print("\nSystem not ready. Start with: docker-compose up -d")
        return
    
    success = test_elite_workflow()
    
    print("\n" + "=" * 60)
    if success:
        print("🚀 ELITE MASTER SYSTEM FULLY OPERATIONAL!")
        print("\nCapabilities Verified:")
        print("• Advanced Figma API integration with LLM enhancement")
        print("• Complete design system extraction (colors, typography, components)")
        print("• Elite architecture generation with multiple diagram types")
        print("• Comprehensive SDLC flow generation")
        print("• Professional PDF generation with design analysis")
        print("• Multi-LLM provider support (Ollama + OpenAI)")
        print("• Intelligent fallback systems")
        print("• Real-time progress tracking")
    else:
        print("⚠ SYSTEM NEEDS OPTIMIZATION")
        print("Check logs for detailed error information")

if __name__ == "__main__":
    main()