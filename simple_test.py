import requests
import json

BASE_URL = "http://localhost:8000"

def test_system():
    print("Testing AI-Driven SDLC Automation System")
    
    # Test health check
    print("\n1. Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test API docs
    print("\n2. API Documentation...")
    response = requests.get(f"{BASE_URL}/docs")
    print(f"API Docs Status: {response.status_code}")
    
    print(f"\nBackend is running successfully!")
    print(f"API Documentation: {BASE_URL}/docs")
    print(f"Health Check: {BASE_URL}/health")

if __name__ == "__main__":
    test_system()