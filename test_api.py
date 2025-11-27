#!/usr/bin/env python3
"""
Test script for AI-Driven SDLC Automation System
Run this after starting the system with docker-compose up --build
"""

import httpx
import asyncio
import json
from uuid import uuid4

BASE_URL = "http://localhost:8000"

async def test_system():
    async with httpx.AsyncClient() as client:
        print("🚀 Testing AI-Driven SDLC Automation System")
        
        # Test health check
        print("\n1. Health Check...")
        response = await client.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        # Create a user first
        print("\n2. Creating User...")
        user_data = {
            "name": "John Doe",
            "email": f"john.doe.{uuid4().hex[:8]}@example.com"
        }
        
        try:
            response = await client.post(f"{BASE_URL}/api/v1/users/", json=user_data)
            print(f"Status: {response.status_code}")
            if response.status_code != 200:
                print(f"Error creating user: {response.text}")
                return
            
            user = response.json()
            user_id = user["id"]
            print(f"User ID: {user_id}")
        
            # Test project creation
            print("\n3. Creating Project...")
            project_data = {
                "user_id": user_id,
                "figma_link": "https://www.figma.com/file/abc123/Sample-Design",
                "project_name": "Sample E-commerce App"
            }
            
            response = await client.post(f"{BASE_URL}/api/v1/projects/", json=project_data)
            print(f"Status: {response.status_code}")
            if response.status_code != 200:
                print(f"Error creating project: {response.text}")
                return
            
            project = response.json()
            project_id = project["id"]
            print(f"Project ID: {project_id}")
            
            # Test Figma parsing
            print("\n4. Parsing Figma File...")
            response = await client.post(f"{BASE_URL}/api/v1/figma/parse/{project_id}")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            # Wait a bit for background task
            await asyncio.sleep(2)
            
            # Test flow generation
            print("\n5. Generating SDLC Flow...")
            response = await client.post(f"{BASE_URL}/api/v1/generate/flow/{project_id}")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            # Wait a bit for background task
            await asyncio.sleep(2)
            
            # Test PDF generation
            print("\n6. Generating PDF...")
            response = await client.post(f"{BASE_URL}/api/v1/generate/pdf/{project_id}")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            # Wait a bit for background task
            await asyncio.sleep(3)
            
            # Check project status
            print("\n7. Checking Project Status...")
            response = await client.get(f"{BASE_URL}/api/v1/projects/{project_id}/status")
            print(f"Status: {response.status_code}")
            print(f"Project Status: {response.json()}")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_system())