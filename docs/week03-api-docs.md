# Week 3: Backend API & SQLite Database Documentation

## Overview
Implemented a persistent REST API using **FastAPI** and **SQLAlchemy** backed by SQLite (`devinsight.db`) with foreign-key enforcement (`PRAGMA foreign_keys = ON`).

## Database Schema & Constraints
- **`users`**: Stores reporters, assignees, and admins with unique email enforcement.
- **`projects`**: Groups issues under unique project keys (`CORE`, `WEB`, `AI`).
- **`issues`**: Enforces valid `status` (`open`, `in_progress`, `resolved`, `closed`) and `priority` (`low`, `medium`, `high`, `critical`) via SQL `CHECK` constraints, plus a composite index on `(project_id, status)`.
- **`comments`**: Cascade-deleted when parent issue is removed.

## API Endpoints Tested
- `GET /health` — Health check (`200 OK`)
- `POST /api/users` & `GET /api/users` — Create and list users
- `POST /api/projects` & `GET /api/projects` — Create and list projects
- `POST /api/issues` — Create issue with FK validation (`201 Created`, `404 Not Found` for invalid IDs, `422` for validation errors)
- `GET /api/issues` — Filter by `status`, `priority`, `project_id`, `keyword` with `limit` & `offset` pagination
- `PATCH /api/issues/{id}` & `POST /api/issues/{id}/status` — Update issue details and enforce allowed status transitions (`400 Bad Request` on invalid transitions)
- `DELETE /api/issues/{id}` — Delete issue (`204 No Content`)
- `POST /api/issues/{id}/comments` & `GET /api/issues/{id}/comments` — Add and list comments
- `GET /api/stats` — Aggregate issue counts by status, priority, category, and project

## Seeding & Running Locally
```bash
pip install -r requirements.txt
python -m scripts.seed_demo --reset
uvicorn app.main:app --reload
```
