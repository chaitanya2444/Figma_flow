from sqlalchemy import Column, ForeignKey, DateTime, JSON, String
from sqlalchemy.sql import func
from app.db.base import Base
import uuid

class DesignMetadata(Base):
    __tablename__ = "design_metadata"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    colors = Column(JSON)
    fonts = Column(JSON)
    spacing = Column(JSON)
    components = Column(JSON)
    layout = Column(JSON)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())