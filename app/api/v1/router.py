from fastapi import APIRouter
from app.api.v1.routes import projects, figma, generate, users

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(figma.router, prefix="/figma", tags=["figma"])
api_router.include_router(generate.router, prefix="/generate", tags=["generate"])