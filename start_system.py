#!/usr/bin/env python3
"""
Quick start script for the AI-Driven SDLC Automation System
"""
import subprocess
import sys
import time
import requests

def check_docker():
    """Check if Docker is running"""
    try:
        subprocess.run(["docker", "--version"], check=True, capture_output=True)
        return True
    except:
        return False

def start_system():
    """Start the complete system"""
    print("🚀 Starting AI-Driven SDLC Automation System")
    print("=" * 50)
    
    if not check_docker():
        print("❌ Docker not found. Please install Docker first.")
        return
    
    print("🐳 Starting with Docker Compose...")
    try:
        # Start the system
        subprocess.run(["docker-compose", "up", "--build", "-d"], check=True)
        
        print("⏳ Waiting for services to start...")
        time.sleep(10)
        
        # Check if backend is running
        for i in range(30):
            try:
                response = requests.get("http://localhost:8000/health", timeout=2)
                if response.status_code == 200:
                    print("✅ Backend is running!")
                    break
            except:
                print(f"⏳ Waiting for backend... ({i+1}/30)")
                time.sleep(2)
        else:
            print("❌ Backend failed to start")
            return
        
        # Check if frontend is running
        print("🌐 Frontend should be available at: http://localhost:3000")
        print("📚 API Documentation: http://localhost:8000/docs")
        print("🏥 Health Check: http://localhost:8000/health")
        
        print("\n✨ System is ready!")
        print("=" * 50)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start system: {e}")

if __name__ == "__main__":
    start_system()