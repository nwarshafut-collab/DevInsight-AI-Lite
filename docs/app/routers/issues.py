"""API router for issues, comments, and statistics."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    CommentCreate,
    CommentOut,
    IssueCreate,
    IssueListOut,
    IssueOut,
    IssueUpdate,
    StatusChange,
)
from app.services import issues as service

router = APIRouter(prefix="/api", tags=["issues"])

@router.post("/issues", response_model=IssueOut, status_code=201)
def create_issue(data: IssueCreate, db: Session = Depends(get_db)):
    return service.create_issue(db, data)

@router.get("/issues", response_model=IssueListOut)
def list_issues(
    status: str | None = None,
    priority: str | None = None,
    project_id: int | None = None,
    keyword: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = service.list_issues(
        db,
        status=status,
        priority=priority,
        project_id=project_id,
        keyword=keyword,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}

@router.get("/issues/{issue_id}", response_model=IssueOut)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    return service.get_issue(db, issue_id)

@router.patch("/issues/{issue_id}", response_model=IssueOut)
def update_issue(issue_id: int, data: IssueUpdate, db: Session = Depends(get_db)):
    return service.update_issue(db, issue_id, data)

@router.post("/issues/{issue_id}/status", response_model=IssueOut)
def change_issue_status(
    issue_id: int, data: StatusChange, db: Session = Depends(get_db)
):
    return service.change_status(db, issue_id, data)

@router.delete("/issues/{issue_id}", status_code=204)
def delete_issue(issue_id: int, db: Session = Depends(get_db)):
    service.delete_issue(db, issue_id)

@router.post("/issues/{issue_id}/comments", response_model=CommentOut, status_code=201)
def add_comment(
    issue_id: int, data: CommentCreate, db: Session = Depends(get_db)
):
    return service.add_comment(db, issue_id, data)

@router.get("/issues/{issue_id}/comments", response_model=list[CommentOut])
def list_comments(issue_id: int, db: Session = Depends(get_db)):
    return service.list_comments(db, issue_id)

@router.get("/stats")
def get_stats(project_id: int | None = None, db: Session = Depends(get_db)):
    return service.get_stats(db, project_id=project_id)