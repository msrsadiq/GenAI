from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from .core.config import settings
from .core.db import Base, engine

# Import models so SQLAlchemy registers them
from . import models
from .models_settings import ProjectSettings  # noqa: F401

# Create tables once (safe on reload)
Base.metadata.create_all(bind=engine)

# Routers
from .routers import (
    health,
    projects,
    requirements,
    testcases,
    tests,
    rag,
    prompts,
    project_settings,
    analysis,                       # optional
    settings as settings_router,    # optional
)

app = FastAPI(title="Testing-Co-Pilot API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return RedirectResponse(url="/docs")

# Mount routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(projects.router, prefix="/projects", tags=["projects"])
app.include_router(requirements.router, prefix="/requirements", tags=["requirements"])
app.include_router(testcases.router, prefix="/testcases", tags=["testcases"])
app.include_router(tests.router, prefix="/tests", tags=["tests"])
app.include_router(rag.router, prefix="/rag", tags=["rag"])
app.include_router(prompts.router, prefix="/prompts", tags=["prompts"])
app.include_router(project_settings.router, prefix="/projects", tags=["project-settings"])
app.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
app.include_router(settings_router.router, prefix="/settings", tags=["settings"])