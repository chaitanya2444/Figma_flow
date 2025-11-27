from sqlalchemy import Column, ForeignKey, DateTime, Text, String
from sqlalchemy.sql import func
from app.db.base import Base
import uuid

class GeneratedDocument(Base):
    __tablename__ = "generated_documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    pdf_path = Column(Text)
    project_flow_text = Column(Text)
    architecture_diagram = Column(Text)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())