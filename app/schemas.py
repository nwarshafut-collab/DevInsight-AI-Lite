"""Pydantic schemas for request validation and response serialization."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

IssueStatus = Literal["open", "in_progress", "resolved", "closed"]
IssuePriority = Literal["low", "medium", "high", "critical"]


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    role: str = Field(default="developer", max_length=20)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str
    role: str
    created_at: datetime


class ProjectCreate(BaseModel):
    key: str = Field(min_length=2, max_length=10, pattern=r"^[A-Z0-9]+$")
    name: str = Field(min_length=2, max_length=100)
    description: str = ""


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    key: str
    name: str
    description: str
    created_at: datetime


class CommentCreate(BaseModel):
    author_id: int
    body: str = Field(min_length=1, max_length=2000)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    issue_id: int
    author_id: int
    body: str
    created_at: datetime


class IssueCreate(BaseModel):
    project_id: int
    reporter_id: int
    assignee_id: int | None = None
    title: str = Field(min_length=3, max_length=150)
    description: str = ""
    category: str = Field(default="bug", max_length=50)
    priority: IssuePriority = "medium"


class IssueUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = None
    category: str | None = Field(default=None, max_length=50)
    priority: IssuePriority | None = None
    status: IssueStatus | None = None
    assignee_id: int | None = None


class StatusChange(BaseModel):
    status: IssueStatus
    comment: str | None = None
    author_id: int | None = None


class IssueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    reporter_id: int
    assignee_id: int | None
    title: str
    description: str
    category: str
    priority: str
    status: str
    created_at: datetime
    updated_at: datetime


class IssueListOut(BaseModel):
    items: list[IssueOut]
    total: int
    limit: int
    offset: int