from urllib.parse import urlencode
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import IssueCreate, IssueUpdate, ProjectCreate
from app.services import issues as service
from app.templating import templates

router = APIRouter(tags=["pages"])
FLASH_MESSAGES = {
    "created": "The issue was created.",
    "updated": "The issue was updated.",
    "deleted": "The issue was deleted.",
    "project_created": "The project was created.",
}

def _field_errors(error: ValidationError) -> dict[str, str]:
    return {str(item["loc"][0]): item["msg"] for item in error.errors() if item.get("loc")}

@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {"projects": service.list_projects(db), "stats": service.get_stats(db), "flash": None},
    )

@router.get("/projects", response_class=HTMLResponse)
def projects_page(request: Request, msg: str | None = None, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        request,
        "projects.html",
        {
            "projects": service.list_projects(db),
            "form": {},
            "errors": {},
            "flash": FLASH_MESSAGES.get(msg or ""),
        },
    )

@router.post("/projects")
def create_project_form(
    request: Request,
    key: str = Form(""),
    name: str = Form(""),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    form = {"key": key.strip().upper(), "name": name, "description": description}
    try:
        service.create_project(db, ProjectCreate(**form))
    except ValidationError as exc:
        return templates.TemplateResponse(
            request,
            "projects.html",
            {
                "projects": service.list_projects(db),
                "form": form,
                "errors": _field_errors(exc),
                "flash": None,
            },
            status_code=422,
        )
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(
            request,
            "projects.html",
            {
                "projects": service.list_projects(db),
                "form": form,
                "errors": {"key": "Project key is already taken."},
                "flash": None,
            },
            status_code=422,
        )
    return RedirectResponse("/projects?msg=project_created", status_code=303)

@router.get("/issues", response_class=HTMLResponse)
def issues_list(
    request: Request,
    q: str | None = None,
    project_id: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    limit: int = 20,
    offset: int = 0,
    msg: str | None = None,
    db: Session = Depends(get_db),
):
    proj_int = int(project_id) if project_id and project_id.isdigit() else None
    items, total = service.list_issues(
        db,
        status=status or None,
        priority=priority or None,
        project_id=proj_int,
        keyword=q or None,
        limit=limit,
        offset=offset,
    )
    active = {
        k: v
        for k, v in {"q": q, "project_id": project_id, "status": status, "priority": priority}.items()
        if v
    }
    return templates.TemplateResponse(
        request,
        "issues/list.html",
        {
            "issues": items,
            "total": total,
            "projects": service.list_projects(db),
            "filters": {
                "q": q,
                "project_id": project_id,
                "status": status,
                "priority": priority,
                "limit": limit,
                "offset": offset,
            },
            "query_string": urlencode(active),
            "flash": FLASH_MESSAGES.get(msg or ""),
        },
    )

@router.get("/issues/new", response_class=HTMLResponse)
def new_issue_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        request,
        "issues/form.html",
        {
            "issue": None,
            "projects": service.list_projects(db),
            "users": service.list_users(db),
            "form": {},
            "errors": {},
            "flash": None,
        },
    )

@router.post("/issues/new")
def create_issue_form(
    request: Request,
    project_id: str = Form(""),
    reporter_id: str = Form(""),
    assignee_id: str = Form(""),
    title: str = Form(""),
    description: str = Form(""),
    category: str = Form("bug"),
    priority: str = Form("medium"),
    db: Session = Depends(get_db),
):
    form = {
        "project_id": project_id,
        "reporter_id": reporter_id,
        "assignee_id": assignee_id or None,
        "title": title,
        "description": description,
        "category": category,
        "priority": priority,
    }
    try:
        issue = service.create_issue(db, IssueCreate(**form))
    except ValidationError as exc:
        return templates.TemplateResponse(
            request,
            "issues/form.html",
            {
                "issue": None,
                "projects": service.list_projects(db),
                "users": service.list_users(db),
                "form": form,
                "errors": _field_errors(exc),
                "flash": None,
            },
            status_code=422,
        )
    return RedirectResponse(f"/issues/{issue.id}?msg=created", status_code=303)

@router.get("/issues/{issue_id}", response_class=HTMLResponse)
def issue_detail(request: Request, issue_id: int, msg: str | None = None, db: Session = Depends(get_db)):
    issue = service.get_issue(db, issue_id)
    transitions = sorted(service.ALLOWED_TRANSITIONS.get(issue.status, set()))
    return templates.TemplateResponse(
        request,
        "issues/detail.html",
        {
            "issue": issue,
            "comments": service.list_comments(db, issue_id),
            "users": service.list_users(db),
            "transitions": transitions,
            "flash": FLASH_MESSAGES.get(msg or ""),
        },
    )

@router.get("/issues/{issue_id}/edit", response_class=HTMLResponse)
def edit_issue_page(request: Request, issue_id: int, db: Session = Depends(get_db)):
    issue = service.get_issue(db, issue_id)
    form = {
        "title": issue.title,
        "description": issue.description,
        "category": issue.category,
        "priority": issue.priority,
        "assignee_id": str(issue.assignee_id) if issue.assignee_id else "",
    }
    return templates.TemplateResponse(
        request,
        "issues/form.html",
        {
            "issue": issue,
            "projects": service.list_projects(db),
            "users": service.list_users(db),
            "form": form,
            "errors": {},
            "flash": None,
        },
    )

@router.post("/issues/{issue_id}/edit")
def update_issue_form(
    request: Request,
    issue_id: int,
    assignee_id: str = Form(""),
    title: str = Form(""),
    description: str = Form(""),
    category: str = Form("bug"),
    priority: str = Form("medium"),
    db: Session = Depends(get_db),
):
    issue = service.get_issue(db, issue_id)
    form = {
        "assignee_id": int(assignee_id) if assignee_id.isdigit() else None,
        "title": title,
        "description": description,
        "category": category,
        "priority": priority,
    }
    try:
        service.update_issue(db, issue_id, IssueUpdate(**form))
    except ValidationError as exc:
        return templates.TemplateResponse(
            request,
            "issues/form.html",
            {
                "issue": issue,
                "projects": service.list_projects(db),
                "users": service.list_users(db),
                "form": form,
                "errors": _field_errors(exc),
                "flash": None,
            },
            status_code=422,
        )
    return RedirectResponse(f"/issues/{issue.id}?msg=updated", status_code=303)

@router.post("/issues/{issue_id}/delete")
def delete_issue_form(issue_id: int, db: Session = Depends(get_db)):
    service.delete_issue(db, issue_id)
    return RedirectResponse("/issues?msg=deleted", status_code=303)