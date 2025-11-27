#!/usr/bin/env python3
"""
Test project creation
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_project_creation():
    """Test creating a project"""
    
    print("Testing project creation...")
    
    # First create a user
    user_data = {
        "name": "Test User",
        "email": "test@example.com"
    }
    
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    if response.status_code != 200:
        print(f"User creation failed: {response.text}")
        return
    
    user = response.json()
    user_id = user["id"]
    print(f"User created: {user_id}")
    
    # Now create project
    project_data = {
        "user_id": user_id,
        "figma_link": "https://www.figma.com/file/test/sample",
        "project_name": "Test Project"
    }
    
    response = requests.post(f"{BASE_URL}/projects/", json=project_data)
    print(f"Project creation status: {response.status_code}")
    
    if response.status_code == 200:
        project = response.json()
        print(f"Project created: {project['id']}")
        print("Success!")
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    test_project_creation()