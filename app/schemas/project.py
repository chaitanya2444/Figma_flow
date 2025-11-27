from pydantic import BaseModel, HttpUrl
from datetime import datetime
from enum import Enum

class ProjectStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ProjectCreate(BaseModel):
    user_id: str
    figma_link: str
    project_name: str

class ProjectResponse(BaseModel):
    id: str
    user_id: str
    figma_link: str
    project_name: str
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}