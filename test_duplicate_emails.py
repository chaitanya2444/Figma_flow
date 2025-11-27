#!/usr/bin/env python3
"""
Test duplicate email creation
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_duplicate_emails():
    """Test creating multiple users with same email"""
    
    print("Testing duplicate email creation...")
    
    user_data = {
        "name": "Test User",
        "email": "test@example.com"
    }
    
    # Create first user
    response1 = requests.post(f"{BASE_URL}/users/", json=user_data)
    print(f"First user: {response1.status_code}")
    if response1.status_code == 200:
        user1 = response1.json()
        print(f"User 1 ID: {user1['id']}")
    
    # Create second user with same email
    response2 = requests.post(f"{BASE_URL}/users/", json=user_data)
    print(f"Second user: {response2.status_code}")
    if response2.status_code == 200:
        user2 = response2.json()
        print(f"User 2 ID: {user2['id']}")
        print("Success: Duplicate emails allowed!")
    else:
        print(f"Error: {response2.text}")

if __name__ == "__main__":
    test_duplicate_emails()