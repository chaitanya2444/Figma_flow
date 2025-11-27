#!/usr/bin/env python3
"""
Test enhanced workflow with progress tracking and dynamic diagrams
"""
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"
FIGMA_URL = "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard"

def test_enhanced_workflow():
    """Test the enhanced workflow with progress tracking"""
    
    print("Testing Enhanced Workflow with Progress Tracking...")
    
    # Create user and project
    user_data = {"name": "Enhanced Test User", "email": "enhanced@test.com"}
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    user_id = response.json()["id"]
    print(f"User created: {user_id}")
    
    project_data = {
        "user_id": user_id,
        "figma_link": FIGMA_URL,
        "project_name": "Enhanced Healthcare Dashboard"
    }
    response = requests.post(f"{BASE_URL}/projects/", json=project_data)
    project_id = response.json()["id"]
    print(f"Project created: {project_id}")
    
    # Start processes
    requests.post(f"{BASE_URL}/figma/parse/{project_id}")
    requests.post(f"{BASE_URL}/generate/flow/{project_id}")
    requests.post(f"{BASE_URL}/generate/pdf/{project_id}")
    
    print("\nTracking PDF Generation Progress:")
    
    # Track progress
    for i in range(20):
        try:
            response = requests.get(f"{BASE_URL}/generate/{project_id}/progress")
            if response.status_code == 200:
                progress = response.json()
                percentage = progress.get('percentage', 0)
                status = progress.get('status', 'Unknown')
                print(f"Progress: {percentage}% - {status}")
                
                if percentage >= 100:
                    print("PDF Generation Complete!")
                    break
        except:
            pass
        
        time.sleep(1)
    
    # Download final PDF
    response = requests.get(f"{BASE_URL}/projects/{project_id}/download")
    if response.status_code == 200:
        filename = f"enhanced_healthcare_{project_id[:8]}.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"Enhanced PDF downloaded: {filename} ({len(response.content)} bytes)")
    
    print("Enhanced workflow test completed!")

if __name__ == "__main__":
    test_enhanced_workflow()