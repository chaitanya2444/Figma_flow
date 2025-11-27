"""
Test with User Provided Figma Data
"""
import sys
import os
import asyncio
sys.path.insert(0, os.path.dirname(__file__))

from test_full_llm_flow import test_full_llm_flow
from app.core.config import settings

async def run_user_test():
    figma_link = "https://www.figma.com/community/file/1575754080520858931/login-pagejason"
    project_name = "Login Page"
    
    print(f"Running test with provided Figma link: {figma_link}")
    print(f"Token configured: {settings.figma_access_token[:10]}...")
    
    await test_full_llm_flow(figma_link, project_name)

if __name__ == "__main__":
    asyncio.run(run_user_test())
