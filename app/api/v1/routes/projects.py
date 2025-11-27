from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

import os

from app.dependencies import get_db
from app.db.models import Project, User
from app.schemas.project import ProjectCreate, ProjectResponse
from app.core.logger import logger

router = APIRouter()

@router.post("/", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):
    """Create a new project"""
    # Verify user exists
    user = db.query(User).filter(User.id == project.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create project
    db_project = Project(
        user_id=project.user_id,
        figma_link=project.figma_link,
        project_name=project.project_name
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    logger.info(f"Created project {db_project.id}")
    return db_project

@router.get("/{project_id}/status", response_model=ProjectResponse)
async def get_project_status(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Get project status"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return project

@router.get("/{project_id}/download")
async def download_project_pdf(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Download project PDF"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    pdf_path = f"files/{project_id}.pdf"
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF not found")
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"{project.project_name}.pdf"
    )