"""FastAPI application entry point for DevInsight AI Lite."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.database import Base, engine
from app.errors import NotFoundError, RuleViolationError
from app.routers import issues, projects, users

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables automatically on startup if they do not exist."""
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="DevInsight AI Lite API",
    version="0.3.0",
    description="Backend API and SQLite persistence for DevInsight AI Lite.",
    lifespan=lifespan,
)

@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(RuleViolationError)
def rule_violation_handler(request: Request, exc: RuleViolationError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(users.router)
app.include_router(projects.router)
app.include_router(issues.router)