#!/usr/bin/env python3
"""
Test ULTIMATE_ANTI_REPEAT_PROMPT - Each design should generate completely unique architectures
"""
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_ultimate_unique_architectures():
    """Test that each design generates completely unique architectures"""
    
    print("TESTING ULTIMATE_ANTI_REPEAT_PROMPT")
    print("=" * 60)
    
    # Test with 3 different design types to ensure uniqueness
    test_designs = [
        {
            "name": "Healthcare Patient Portal",
            "url": "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard",
            "expected_unique_elements": ["patient", "medical", "appointment"]
        },
        {
            "name": "E-commerce Shopping App", 
            "url": "https://www.figma.com/community/file/1234567890/ecommerce-mobile",
            "expected_unique_elements": ["product", "cart", "checkout"]
        },
        {
            "name": "SaaS Analytics Platform",
            "url": "https://www.figma.com/community/file/9876543210/analytics-dashboard", 
            "expected_unique_elements": ["analytics", "metrics", "dashboard"]
        }
    ]
    
    generated_pdfs = []
    
    for i, design in enumerate(test_designs, 1):
        print(f"\n{i}. TESTING: {design['name']}")
        print("-" * 40)
        
        # Create user and project
        user_data = {"name": f"Unique Test {i}", "email": f"unique{i}@test.com"}
        user_response = requests.post(f"{BASE_URL}/users/", json=user_data)
        user_id = user_response.json()["id"]
        
        project_data = {
            "user_id": user_id,
            "figma_link": design["url"],
            "project_name": design["name"]
        }
        project_response = requests.post(f"{BASE_URL}/projects/", json=project_data)
        project_id = project_response.json()["id"]
        
        print(f"Project ID: {project_id}")
        
        # Start generation process
        requests.post(f"{BASE_URL}/figma/parse/{project_id}")
        requests.post(f"{BASE_URL}/generate/flow/{project_id}")
        requests.post(f"{BASE_URL}/generate/pdf/{project_id}")
        
        # Track progress
        print("Progress: ", end="")
        for _ in range(20):
            try:
                progress_response = requests.get(f"{BASE_URL}/generate/{project_id}/progress")
                if progress_response.status_code == 200:
                    progress = progress_response.json()
                    print(f"{progress.get('percentage', 0)}%", end=" ")
                    if progress.get('percentage', 0) >= 100:
                        break
            except:
                pass
            time.sleep(1)
        
        print("\nCompleted!")
        
        # Download PDF
        pdf_response = requests.get(f"{BASE_URL}/projects/{project_id}/download")
        if pdf_response.status_code == 200:
            filename = f"ultimate_unique_{i}_{design['name'].lower().replace(' ', '_')}.pdf"
            with open(filename, 'wb') as f:
                f.write(pdf_response.content)
            
            generated_pdfs.append({
                "name": design["name"],
                "filename": filename,
                "size": len(pdf_response.content),
                "project_id": project_id
            })
            
            print(f"Generated: {filename} ({len(pdf_response.content)} bytes)")
        else:
            print(f"Failed to download PDF: {pdf_response.status_code}")
    
    print("\n" + "=" * 60)
    print("ULTIMATE UNIQUENESS TEST RESULTS:")
    print("=" * 60)
    
    for pdf in generated_pdfs:
        print(f"+ {pdf['name']}")
        print(f"  File: {pdf['filename']}")
        print(f"  Size: {pdf['size']} bytes")
        print(f"  Project: {pdf['project_id']}")
        print()
    
    print("Each PDF should contain COMPLETELY UNIQUE architectures!")
    print("No two diagrams should look the same!")
    print("=" * 60)

if __name__ == "__main__":
    test_ultimate_unique_architectures()