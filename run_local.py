#!/usr/bin/env python3
"""
Local runner for testing the upgraded PDF service with Mermaid diagrams
"""
import uvicorn
import os
import sys

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

if __name__ == "__main__":
    print("Starting AI-Driven SDLC Automation System (Local Mode)")
    print("With REAL LLM-powered content generation!")
    print()
    print("Backend API: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")
    print()
    print("Note: Database features disabled in local mode")
    print("LLM-powered PDF generation is ACTIVE!")
    print()
    
    # Set environment for local testing
    os.environ["DATABASE_URL"] = "sqlite:///./test.db"
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )