from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session


from app.dependencies import get_db
from app.db.models import Project, DesignMetadata
from app.db.models.project import ProjectStatus
from app.services.elite_figma_parser import EliteFigmaParser
from app.schemas.design_metadata import DesignMetadataResponse
from app.core.logger import logger

router = APIRouter()

async def parse_figma_background(project_id: str, figma_url: str, db: Session):
    """Background task to parse Figma file"""
    try:
        # Update project status
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = ProjectStatus.PROCESSING
            db.commit()
        
        # Parse Figma file with EliteFigmaParser (has LLM fallbacks)
        parser = EliteFigmaParser()
        analysis = await parser.parse_figma_design(figma_url, project.project_name)
        
        # Extract design system data from analysis
        design_system = analysis.get("design_system", {})
        design_tokens = design_system.get("design_tokens", {})
        
        # Map colors from design system
        colors_dict = {}
        if "colors" in design_tokens:
            colors_data = design_tokens["colors"]
            if isinstance(colors_data, dict):
                for key, value in colors_data.items():
                    if isinstance(value, str):
                        colors_dict[key] = value
                    elif isinstance(value, dict):
                        for sub_key, sub_value in value.items():
                            colors_dict[f"{key}_{sub_key}"] = sub_value
        
        # Also include extracted colors from Figma API
        if analysis.get("extracted_colors"):
            colors_dict.update(analysis["extracted_colors"])
        
        # Map fonts from design system
        fonts_dict = {}
        if "typography" in design_tokens:
            typography = design_tokens["typography"]
            if isinstance(typography, dict) and "fontFamily" in typography:
                font_family = typography["fontFamily"]
                if isinstance(font_family, dict):
                    fonts_dict = font_family
                else:
                    fonts_dict["primary"] = str(font_family)
        
        # Also include extracted typography
        if analysis.get("extracted_typography"):
            fonts_dict.update(analysis["extracted_typography"])
        
        # Map spacing from design system
        spacing_dict = {"md": 16}  # Default
        if "spacing" in design_tokens:
            spacing_dict = design_tokens["spacing"]
        
        # Map components
        components_dict = {}
        if "components" in design_system:
            components_dict = design_system["components"]
        
        extracted_components = analysis.get("extracted_components", {})
        if isinstance(extracted_components, dict):
            components_dict.update(extracted_components)
        
        # Create layout structure enriched with real Figma insights
        raw_page_names = analysis.get("pages", [])
        flattened_components = []
        if isinstance(extracted_components, dict):
            for comp_values in extracted_components.values():
                if isinstance(comp_values, list):
                    flattened_components.extend(comp_values)
                elif isinstance(comp_values, dict):
                    flattened_components.extend(comp_values.keys())
                elif isinstance(comp_values, str):
                    flattened_components.append(comp_values)
        
        def _contains_keywords(items, keywords):
            for item in items:
                lower_item = str(item).lower()
                for keyword in keywords:
                    if keyword in lower_item:
                        return True
            return False
        
        def _infer_navigation_type(pages, component_names):
            haystack = " ".join([*pages, *component_names]).lower()
            if any(token in haystack for token in ["sidebar", "drawer", "nav panel"]):
                return "sidebar"
            if any(token in haystack for token in ["tab", "bottom", "mobile", "ios", "android"]):
                return "bottom_tabs"
            return "web"
        
        structure_info = {
            "raw_page_names": raw_page_names,
            "raw_component_names": flattened_components,
            "page_component_map": extracted_components,
            "navigation_type": _infer_navigation_type(raw_page_names, flattened_components),
            "has_data_tables": _contains_keywords(flattened_components, ["table", "grid", "report", "analytics", "chart"]),
            "has_forms": _contains_keywords(flattened_components, ["form", "input", "field", "signup", "contact"]),
            "has_chat_realtime": _contains_keywords(flattened_components, ["chat", "message", "realtime", "live", "inbox"]),
            "has_auth_flow": _contains_keywords(raw_page_names + flattened_components, ["login", "auth", "signin", "sign-up", "reset"]),
            "figma_summary": analysis.get("metadata", {})
        }
        
        layout_dict = {
            "structure": structure_info,
            "grid": design_tokens.get("layout", {}).get("grid", {}) if "layout" in design_tokens else {}
        }
        
        # Save metadata to database
        db_metadata = DesignMetadata(
            project_id=project_id,
            colors=colors_dict,
            fonts=fonts_dict,
            spacing=spacing_dict,
            components=components_dict,
            layout=layout_dict
        )
        db.add(db_metadata)
        
        # Update project status
        if project:
            project.status = ProjectStatus.COMPLETED
            db.commit()
        
        logger.info(f"Successfully parsed Figma file for project {project_id}")
        
    except Exception as e:
        logger.error(f"Error parsing Figma file: {e}")
        import traceback
        logger.error(traceback.format_exc())
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = ProjectStatus.FAILED
            db.commit()

@router.post("/parse/{project_id}")
async def parse_figma_file(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Parse Figma file and extract design metadata"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Add background task
        background_tasks.add_task(parse_figma_background, project_id, project.figma_link, db)
        
        return {"message": "Figma parsing started", "project_id": project_id}
    except Exception as e:
        logger.error(f"Error in parse_figma_file: {e}")
        return {"status": "failed", "error": str(e)}

@router.get("/{project_id}/metadata", response_model=DesignMetadataResponse)
async def get_design_metadata(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Get extracted design metadata"""
    metadata = db.query(DesignMetadata).filter(DesignMetadata.project_id == project_id).first()
    if not metadata:
        raise HTTPException(status_code=404, detail="Design metadata not found")
    
    return metadata