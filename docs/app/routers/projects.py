"""API router for projects."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ProjectCreate, ProjectOut
from app.services import issues as service

router = APIRouter(prefix="/api/projects", tags=["projects"])

@router.post("", response_model=ProjectOut, status_code=201)
def create_project(data: ProjectCreate, db: Session = Depends(get_db)):
    try:
        return service.create_project(db, data)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project key already exists") from exc

@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return service.list_projects(db)

@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    return service.get_project(db, project_id)