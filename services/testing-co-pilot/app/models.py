from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from .core.db import Base

def uuid4_str():
    return str(uuid.uuid4())

class Project(Base):
    __tablename__ = "projects"
    id          = Column(String, primary_key=True, default=uuid4_str)
    name        = Column(String, unique=True, nullable=False)
    domain      = Column(String, nullable=False)
    brief       = Column(Text, default="")
    tech_stack  = Column(Text, default="")
    figma_url   = Column(Text, default="")
    app_url     = Column(Text, default="")
    compliances = Column(Text, default="")
    created_at  = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at  = Column(DateTime, default=datetime.utcnow, nullable=False)

    requirements = relationship(
        "Requirement", back_populates="project",
        cascade="all, delete-orphan", passive_deletes=True
    )
    test_cases = relationship(
        "TestCase", back_populates="project",
        cascade="all, delete-orphan", passive_deletes=True
    )
    settings_obj = relationship(
        "ProjectSettings", back_populates="project",
        cascade="all, delete-orphan", passive_deletes=True, uselist=False
    )

class Requirement(Base):
    __tablename__ = "requirements"
    id          = Column(String, primary_key=True, default=uuid4_str)
    project_id  = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title       = Column(String, nullable=False)
    description = Column(Text, default="")
    external_id = Column(String, default="")
    created_at  = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at  = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="requirements")

class TestCase(Base):
    __tablename__ = "test_cases"
    id            = Column(String, primary_key=True, default=uuid4_str)
    project_id    = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    requirement_id= Column(String, ForeignKey("requirements.id", ondelete="SET NULL"), nullable=True, index=True)
    title         = Column(String, nullable=False)
    test_type     = Column(String, nullable=False)
    priority      = Column(String, default="P3")
    steps_json    = Column(Text, default="[]")
    expected_json = Column(Text, default="[]")
    created_at    = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at    = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="test_cases")