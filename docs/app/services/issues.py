"""Business logic and database queries for issues, projects, and users."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.errors import NotFoundError, RuleViolationError
from app.models import Comment, Issue, Project, User
from app.schemas import CommentCreate, IssueCreate, IssueUpdate, ProjectCreate, StatusChange, UserCreate

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "open": {"in_progress", "resolved", "closed"},
    "in_progress": {"open", "resolved", "closed"},
    "resolved": {"closed", "in_progress"},
    "closed": {"open"},
}

def _require_exists(db: Session, model, record_id: int, label: str) -> None:
    if db.get(model, record_id) is None:
        raise NotFoundError(f"{label} {record_id} does not exist")

def create_user(db: Session, data: UserCreate) -> User:
    user = User(full_name=data.full_name, email=data.email, role=data.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def list_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))

def create_project(db: Session, data: ProjectCreate) -> Project:
    project = Project(key=data.key, name=data.name, description=data.description)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

def list_projects(db: Session) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.id)))

def get_project(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError(f"project {project_id} does not exist")
    return project

def create_issue(db: Session, data: IssueCreate) -> Issue:
    _require_exists(db, Project, data.project_id, "project")
    _require_exists(db, User, data.reporter_id, "reporter")
    if data.assignee_id is not None:
        _require_exists(db, User, data.assignee_id, "assignee")

    issue = Issue(**data.model_dump())
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue

def list_issues(
    db: Session,
    status: str | None = None,
    priority: str | None = None,
    project_id: int | None = None,
    keyword: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Issue], int]:
    stmt = select(Issue)
    count_stmt = select(func.count(Issue.id))

    if status:
        stmt = stmt.where(Issue.status == status)
        count_stmt = count_stmt.where(Issue.status == status)
    if priority:
        stmt = stmt.where(Issue.priority == priority)
        count_stmt = count_stmt.where(Issue.priority == priority)
    if project_id is not None:
        stmt = stmt.where(Issue.project_id == project_id)
        count_stmt = count_stmt.where(Issue.project_id == project_id)
    if keyword:
        pattern = f"%{keyword.strip()}%"
        stmt = stmt.where(Issue.title.ilike(pattern))
        count_stmt = count_stmt.where(Issue.title.ilike(pattern))

    total = db.scalar(count_stmt) or 0
    items = list(db.scalars(stmt.order_by(Issue.id.desc()).limit(limit).offset(offset)))
    return items, total

def get_issue(db: Session, issue_id: int) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise NotFoundError(f"issue {issue_id} does not exist")
    return issue

def update_issue(db: Session, issue_id: int, data: IssueUpdate) -> Issue:
    issue = get_issue(db, issue_id)
    updates = data.model_dump(exclude_unset=True)
    if "assignee_id" in updates and updates["assignee_id"] is not None:
        _require_exists(db, User, updates["assignee_id"], "assignee")
    for field, value in updates.items():
        setattr(issue, field, value)
    db.commit()
    db.refresh(issue)
    return issue

def change_status(db: Session, issue_id: int, data: StatusChange) -> Issue:
    issue = get_issue(db, issue_id)
    if data.status == issue.status:
        return issue
    if data.status not in ALLOWED_TRANSITIONS[issue.status]:
        raise RuleViolationError(
            f"an issue cannot move from {issue.status} to {data.status}"
        )
    issue.status = data.status
    if data.comment:
        if data.author_id is None:
            raise RuleViolationError("a comment needs an author_id")
        _require_exists(db, User, data.author_id, "author")
        db.add(Comment(issue_id=issue.id, author_id=data.author_id, body=data.comment))
    db.commit()
    db.refresh(issue)
    return issue

def delete_issue(db: Session, issue_id: int) -> None:
    issue = get_issue(db, issue_id)
    db.delete(issue)
    db.commit()

def add_comment(db: Session, issue_id: int, data: CommentCreate) -> Comment:
    _require_exists(db, Issue, issue_id, "issue")
    _require_exists(db, User, data.author_id, "author")
    comment = Comment(issue_id=issue_id, author_id=data.author_id, body=data.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def list_comments(db: Session, issue_id: int) -> list[Comment]:
    _require_exists(db, Issue, issue_id, "issue")
    return list(
        db.scalars(
            select(Comment).where(Comment.issue_id == issue_id).order_by(Comment.id)
        )
    )

def _count_by(db: Session, column, project_id: int | None) -> dict[str, int]:
    stmt = select(column, func.count()).group_by(column)
    if project_id is not None:
        stmt = stmt.where(Issue.project_id == project_id)
    return {value: count for value, count in db.execute(stmt)}

def get_stats(db: Session, project_id: int | None = None) -> dict:
    by_status = _count_by(db, Issue.status, project_id)
    by_category = _count_by(db, Issue.category, project_id)
    by_priority = _count_by(db, Issue.priority, project_id)

    total = sum(by_status.values())
    active = by_status.get("open", 0) + by_status.get("in_progress", 0)

    per_project_rows = db.execute(
        select(Project.key, Project.name, func.count(Issue.id))
        .join(Issue, Issue.project_id == Project.id, isouter=True)
        .group_by(Project.id, Project.key, Project.name)
        .order_by(Project.key)
    )
    per_project = [
        {"key": key, "name": name, "issues": count}
        for key, name, count in per_project_rows
    ]

    return {
        "total": total,
        "active": active,
        "by_status": by_status,
        "by_category": by_category,
        "by_priority": by_priority,
        "per_project": per_project,
    }