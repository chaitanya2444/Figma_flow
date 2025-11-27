from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Dict, Any, Optional

class DesignMetadataResponse(BaseModel):
    id: UUID
    project_id: UUID
    colors: Optional[Dict[str, Any]]
    fonts: Optional[Dict[str, Any]]
    spacing: Optional[Dict[str, Any]]
    components: Optional[Dict[str, Any]]
    layout: Optional[Dict[str, Any]]
    extracted_at: datetime
    
    model_config = {"from_attributes": True}