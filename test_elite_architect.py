#!/usr/bin/env python3
"""
Test Elite Architect with different Figma design types
"""
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_different_designs():
    """Test elite architect with various design types"""
    
    designs = [
        {
            "name": "E-commerce Mobile App",
            "url": "https://www.figma.com/community/file/1234567890/ecommerce-mobile",
            "expected_type": "Mobile Application"
        },
        {
            "name": "SaaS Analytics Dashboard", 
            "url": "https://www.figma.com/community/file/9876543210/analytics-dashboard",
            "expected_type": "Complex Dashboard"
        },
        {
            "name": "Healthcare Patient Portal",
            "url": "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard", 
            "expected_type": "Healthcare Application"
        }
    ]
    
    for design in designs:
        print(f"\nTesting Elite Architect with: {design['name']}")
        
        # Create user and project
        user_data = {"name": f"Architect Test", "email": f"architect@{design['name'].lower().replace(' ', '')}.com"}
        user_response = requests.post(f"{BASE_URL}/users/", json=user_data)
        user_id = user_response.json()["id"]
        
        project_data = {
            "user_id": user_id,
            "figma_link": design["url"],
            "project_name": design["name"]
        }
        project_response = requests.post(f"{BASE_URL}/projects/", json=project_data)
        project_id = project_response.json()["id"]
        
        # Start generation process
        requests.post(f"{BASE_URL}/figma/parse/{project_id}")
        requests.post(f"{BASE_URL}/generate/flow/{project_id}")
        requests.post(f"{BASE_URL}/generate/pdf/{project_id}")
        
        # Wait for completion
        for i in range(15):
            status_response = requests.get(f"{BASE_URL}/projects/{project_id}/status")
            if status_response.json()["status"] == "completed":
                break
            time.sleep(1)
        
        # Download and analyze
        pdf_response = requests.get(f"{BASE_URL}/projects/{project_id}/download")
        if pdf_response.status_code == 200:
            filename = f"elite_architect_{design['name'].lower().replace(' ', '_')}.pdf"
            with open(filename, 'wb') as f:
                f.write(pdf_response.content)
            
            print(f"Generated unique architecture for {design['name']}")
            print(f"   PDF Size: {len(pdf_response.content)} bytes")
            print(f"   Expected Type: {design['expected_type']}")
            print(f"   File: {filename}")
        else:
            print(f"Failed to generate PDF for {design['name']}")
    
    print(f"\nElite Architect Test Complete!")
    print("Each design should have generated a completely unique architecture!")

if __name__ == "__main__":
    test_different_designs()