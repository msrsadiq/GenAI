from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from .core.db import Base

def uuid4_str():
    return str(uuid.uuid4())

class ProjectSettings(Base):
    __tablename__ = "project_settings"
    id          = Column(String, primary_key=True, default=uuid4_str)
    project_id  = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    llm_provider= Column(String, default="ollama")
    llm_model   = Column(String, default="llama3.1:8b")
    api_base    = Column(String, default="http://localhost:11434")
    api_key     = Column(Text, default="")
    updated_at  = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="settings_obj")