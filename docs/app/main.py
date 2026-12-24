from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from app.database import Base, engine
from app.errors import NotFoundError, RuleViolationError
from app.routers import issues, pages, projects, users
from app.templating import templates

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="DevInsight AI Lite", version="0.4.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

def wants_html(request: Request) -> bool:
    return not request.url.path.startswith("/api/") and "text/html" in request.headers.get("accept", "")

@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError):
    if wants_html(request):
        return templates.TemplateResponse(
            request, "error.html", {"status_code": 404, "detail": str(exc), "flash": None}, status_code=404
        )
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(RuleViolationError)
def rule_violation_handler(request: Request, exc: RuleViolationError):
    if wants_html(request):
        return templates.TemplateResponse(
            request, "error.html", {"status_code": 400, "detail": str(exc), "flash": None}, status_code=400
        )
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(pages.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(issues.router)