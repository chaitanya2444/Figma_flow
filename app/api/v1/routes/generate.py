from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

import os
import json

from app.dependencies import get_db
from app.db.models import Project, DesignMetadata, GeneratedDocument
from app.db.models.project import ProjectStatus
from app.services.flow_generator import FlowGenerator
from app.services.elite_architecture_generator import EliteArchitectureGenerator
from app.services.pdf_service import PDFService
from app.schemas.generated_document import GeneratedDocumentResponse
from app.core.logger import logger
from app.services.progress_tracker import ProgressTracker
from app.services.diagram_generator import generate_dynamic_diagrams

router = APIRouter()

async def generate_flow_background(project_id: str, db: Session):
    """Background task to generate SDLC flow"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        metadata = db.query(DesignMetadata).filter(DesignMetadata.project_id == project_id).first()
        
        # Use REAL metadata only - NO FALLBACKS
        if not metadata:
            raise ValueError(f"No design metadata for project {project_id}—run Figma parse first")
        
        design_data = {
            "colors": metadata.colors,
            "fonts": metadata.fonts,
            "spacing": metadata.spacing,
            "components": metadata.components,
            "layout": metadata.layout,
            "structure": metadata.layout.get('structure', {}) if metadata.layout else {}
        }
        
        # Generate comprehensive architecture and flow
        flow_generator = FlowGenerator()
        arch_generator = EliteArchitectureGenerator()
        
        # Create design analysis for architecture generation
        design_analysis = {
            "project_name": project.project_name,
            "figma_link": project.figma_link,
            "extracted_colors": design_data.get("colors", {}),
            "extracted_typography": design_data.get("fonts", {}),
            "extracted_components": design_data.get("components", {}),
            "design_system": {"design_tokens": design_data},
            "metadata": {
                "color_count": len(design_data.get("colors", {})),
                "component_count": len(str(design_data.get("components", {}))),
                "page_count": 1
            }
        }
        
        flow_text = flow_generator.generate_sdlc_flow(project.project_name, design_data)
        try:
            architecture = await arch_generator.generate_complete_architecture(design_analysis)
            diagram = architecture.get("system_diagrams", {}).get("high_level_architecture", "")
        except Exception as e:
            logger.error(f"Architecture generation failed: {e}")
            architecture = {"system_diagrams": {"high_level_architecture": "flowchart TD\n    A[System] --> B[Components]"}}
            diagram = architecture["system_diagrams"]["high_level_architecture"]
        
        # Save comprehensive generated document
        try:
            arch_json = json.dumps(architecture, indent=2)
        except Exception:
            arch_json = str(architecture)
        
        doc = GeneratedDocument(
            project_id=project_id,
            project_flow_text=flow_text,
            architecture_diagram=arch_json
        )
        db.add(doc)
        db.commit()
        
        logger.info(f"Generated flow for project {project_id}")
        
    except Exception as e:
        logger.error(f"Error generating flow: {e}")

async def generate_pdf_background(project_id: str, db: Session):
    """Background task to generate PDF with progress tracking"""
    try:
        # Start progress tracking
        ProgressTracker.start_progress(project_id, 5)
        
        ProgressTracker.update_progress(project_id, 1, "Loading project data...")
        project = db.query(Project).filter(Project.id == project_id).first()
        metadata = db.query(DesignMetadata).filter(DesignMetadata.project_id == project_id).first()
        document = db.query(GeneratedDocument).filter(GeneratedDocument.project_id == project_id).first()
        
        ProgressTracker.update_progress(project_id, 2, "Analyzing design metadata...")
        # Use REAL metadata only - NO FALLBACKS
        if not metadata:
            raise ValueError(f"No design metadata for project {project_id}—run Figma parse first")
        
        design_data = {
            "colors": metadata.colors,
            "fonts": metadata.fonts,
            "spacing": metadata.spacing,
            "components": metadata.components,
            "layout": metadata.layout,
            "structure": metadata.layout.get('structure', {}) if metadata.layout else {}
        }
        
        flow_text = document.project_flow_text if document else "SDLC flow generation in progress..."
        
        ProgressTracker.update_progress(project_id, 3, "Generating Figma-style diagrams...")
        
        # Generate Figma-style diagrams
        figma_diagrams = generate_dynamic_diagrams(project.project_name, project.figma_link, design_data)
        
        # Generate PDF
        pdf_service = PDFService()
        pdf_path = f"files/{project_id}.pdf"
        
        # Ensure files directory exists
        os.makedirs("files", exist_ok=True)
        
        ProgressTracker.update_progress(project_id, 4, "Creating PDF document...")
        pdf_service.generate_project_pdf(
            project.project_name,
            project.figma_link,
            design_data,
            flow_text,
            pdf_path,
            figma_diagrams
        )
        
        ProgressTracker.update_progress(project_id, 5, "Finalizing...")
        # Update or create document with PDF path
        if document:
            document.pdf_path = pdf_path
        else:
            document = GeneratedDocument(
                project_id=project_id,
                pdf_path=pdf_path,
                project_flow_text=flow_text
            )
            db.add(document)
        
        db.commit()
        
        ProgressTracker.complete_progress(project_id)
        logger.info(f"Generated PDF for project {project_id}")
        
    except Exception as e:
        ProgressTracker.update_progress(project_id, 0, f"Error: {str(e)}")
        logger.error(f"Error generating PDF: {e}")

@router.post("/flow/{project_id}")
async def generate_sdlc_flow(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate SDLC flow document"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Check if parse is completed
    if project.status != ProjectStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Figma parse must complete before flow generation")
    
    background_tasks.add_task(generate_flow_background, project_id, db)
    
    return {"message": "Flow generation started", "project_id": project_id}

@router.post("/pdf/{project_id}")
async def generate_project_pdf(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate project PDF document"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    background_tasks.add_task(generate_pdf_background, project_id, db)
    
    return {"message": "PDF generation started", "project_id": project_id}

@router.get("/{project_id}/document", response_model=GeneratedDocumentResponse)
async def get_generated_document(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Get generated document details"""
    document = db.query(GeneratedDocument).filter(GeneratedDocument.project_id == project_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Generated document not found")
    
    return document

from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.services.unified_pdf_generator import UnifiedPDFGenerator

class UnifiedRequest(BaseModel):
    figma_link: str
    figma_token: Optional[str] = None
    json_report: Optional[Dict[str, Any]] = None

@router.post("/unified")
async def generate_unified_report(
    request: UnifiedRequest,
    background_tasks: BackgroundTasks
):
    """
    Generate a unified PDF report directly from inputs.
    Accepts Figma Link, Token, and JSON Report.
    """
    generator = UnifiedPDFGenerator()
    
    # Generate in background to avoid blocking
    # Note: In a real app, we'd want to track this task ID
    # For now, we'll just trigger it
    
    async def run_generation():
        try:
            output_path = await generator.generate(
                figma_link=request.figma_link,
                figma_token=request.figma_token,
                json_report=request.json_report,
                output_filename=f"files/unified_{os.urandom(4).hex()}.pdf"
            )
            logger.info(f"Unified report generated: {output_path}")
        except Exception as e:
            logger.error(f"Unified generation failed: {e}")

    background_tasks.add_task(run_generation)
    
    return {"message": "Unified report generation started", "status": "processing"}

@router.get("/{project_id}/progress")
async def get_pdf_progress(
    project_id: str
):
    """Get PDF generation progress"""
    progress = ProgressTracker.get_progress(project_id)
    return progress
```