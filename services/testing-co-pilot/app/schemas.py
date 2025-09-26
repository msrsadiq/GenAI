from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field

# -------- Projects --------
class ProjectIn(BaseModel):
    name: str = Field(..., min_length=1)
    domain: str = Field(..., min_length=1)
    brief: str = ""
    tech_stack: str = ""
    figma_url: str = ""
    app_url: str = ""
    compliances: str = ""

class ProjectOut(ProjectIn):
    id: str
    created_at: datetime
    updated_at: datetime

# -------- Requirements --------
class ReqIn(BaseModel):
    project_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    description: str = ""
    external_id: str = ""

class ReqOut(ReqIn):
    id: str
    version: int
    created_at: datetime
    updated_at: datetime

# -------- Test Cases --------
class TestCaseIn(BaseModel):
    project_id: str = Field(..., min_length=1)
    requirement_id: Optional[str] = None
    title: str = Field(..., min_length=1)
    test_type: str = "Functional Testing"
    priority: str = "P2"
    steps: List[str] = []
    expected: List[str] = []
    data_sets: List[Any] = []

class TestCaseOut(TestCaseIn):
    id: str
    created_at: datetime

# -------- LLM Settings (per project) --------
class SettingsIn(BaseModel):
    llm_provider: str = Field(default="ollama")
    llm_model: str = Field(default="llama3.1:8b")
    api_base: str = ""
    api_key: str = ""

class SettingsOut(SettingsIn):
    project_id: str
    updated_at: datetime

# -------- Tests.generate --------
class AdvancedOption(BaseModel):
    key: str
    enabled: bool = True

class GenerateRequest(BaseModel):
    project_id: str = Field(..., min_length=1)
    test_type: str = "Functional Testing"
    requirement_text: str = Field(..., min_length=1)
    search_queries: List[str] = []
    advanced_options: List[AdvancedOption] = []

class GeneratedTest(BaseModel):
    title: str
    steps: List[str]
    expected: str
    test_type: str
    priority: str = "Medium"

class GenerateResponse(BaseModel):
    tests: List[GeneratedTest]
    created_at: datetime