from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class GeneratedDocumentResponse(BaseModel):
    id: UUID
    project_id: UUID
    pdf_path: Optional[str]
    project_flow_text: Optional[str]
    architecture_diagram: Optional[str]
    generated_at: datetime
    
    model_config = {"from_attributes": True}