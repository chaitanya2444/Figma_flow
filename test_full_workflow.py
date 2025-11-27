#!/usr/bin/env python3
"""
Test the complete workflow: user -> project -> figma -> flow -> pdf
"""
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"
FIGMA_URL = "https://www.figma.com/community/file/1026733583562048041/healthcare-dashboard"

def test_full_workflow():
    """Test the complete workflow"""
    
    print("Testing complete workflow...")
    
    # Step 1: Create User
    print("1. Creating user...")
    user_data = {"name": "Test User", "email": "test@example.com"}
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    if response.status_code != 200:
        print(f"User creation failed: {response.text}")
        return
    user_id = response.json()["id"]
    print(f"User created: {user_id}")
    
    # Step 2: Create Project
    print("2. Creating project...")
    project_data = {
        "user_id": user_id,
        "figma_link": FIGMA_URL,
        "project_name": "Test Healthcare Dashboard"
    }
    response = requests.post(f"{BASE_URL}/projects/", json=project_data)
    if response.status_code != 200:
        print(f"Project creation failed: {response.text}")
        return
    project_id = response.json()["id"]
    print(f"Project created: {project_id}")
    
    # Step 3: Parse Figma
    print("3. Parsing Figma...")
    response = requests.post(f"{BASE_URL}/figma/parse/{project_id}")
    print(f"Figma parse status: {response.status_code}")
    if response.status_code != 200:
        print(f"Figma parse failed: {response.text}")
        return
    print("Figma parsing initiated")
    
    # Step 4: Generate Flow
    print("4. Generating flow...")
    response = requests.post(f"{BASE_URL}/generate/flow/{project_id}")
    print(f"Flow generation status: {response.status_code}")
    if response.status_code != 200:
        print(f"Flow generation failed: {response.text}")
        return
    print("Flow generation initiated")
    
    # Step 5: Generate PDF
    print("5. Generating PDF...")
    response = requests.post(f"{BASE_URL}/generate/pdf/{project_id}")
    print(f"PDF generation status: {response.status_code}")
    if response.status_code != 200:
        print(f"PDF generation failed: {response.text}")
        return
    print("PDF generation initiated")
    
    # Step 6: Check Status
    print("6. Checking project status...")
    for i in range(10):
        response = requests.get(f"{BASE_URL}/projects/{project_id}/status")
        if response.status_code == 200:
            status = response.json()["status"]
            print(f"   Status: {status}")
            if status in ["completed", "failed"]:
                break
        time.sleep(2)
    
    print("Workflow test completed!")

if __name__ == "__main__":
    test_full_workflow()