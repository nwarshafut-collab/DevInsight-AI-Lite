# Software Requirements Specification (SRS) — DevInsight AI Lite

## 1. Functional Requirements

| ID | Requirement Description | Priority |
| :--- | :--- | :--- |
| FR-1 | The system MUST allow a reporter to submit a new issue with title, description, category, and priority. | Must |
| FR-2 | The system MUST allow users to list and filter issues by status, priority, or keyword in pages of 20 items. | Must |
| FR-3 | The system MUST let the reporter, the assignee, or an administrator edit an issue's status or details. | Must |
| FR-4 | The system MUST allow users to add comments to an existing issue. | Must |
| FR-5 | The system MUST support grouping issues under specific projects. | Should |
| FR-6 | The system SHOULD suggest a category and priority for a new issue using the AI model endpoint (`/analyze`). | Should |
| FR-7 | The system MUST validate all incoming issue fields and reject malformed or duplicate records with clear error messages. | Must |
| FR-8 | The system MUST generate summary statistics (counts by status, priority, and category). | Must |

## 2. Non-Functional Requirements (Measurable Quality Constraints)

| ID | Category | Measurable Constraint |
| :--- | :--- | :--- |
| NFR-1 | Performance | API read endpoints (`GET /api/issues`) MUST respond within **200 ms** on the server for up to 1,000 issues. |
| NFR-2 | Reliability | The backend API MUST maintain **99.5%** uptime during active training/testing hours and never crash on invalid JSON input (return HTTP `400` or `422`). |
| NFR-3 | Security | Only authenticated users (reporter, assignee, or admin) MAY modify or delete an issue; unauthorized requests MUST return HTTP `401` or `403`. |
| NFR-4 | Maintainability | Core domain models (`models.py`) MUST have zero dependencies on web frameworks or CLI libraries (Clean Architecture inward dependency rule). |
| NFR-5 | Usability | All API error responses MUST return structured JSON containing a human-readable `detail` field. |

## 3. Requirement-to-Feature Traceability Mapping

| Requirement ID | Planned Feature / Module | Target Sprint |
| :--- | :--- | :--- |
| FR-1, FR-3, FR-4, FR-5 | Database schema & REST API CRUD endpoints (`issues`, `projects`, `comments`) | Week 3 |
| FR-2, FR-7, FR-8 | Validation, filtering, pagination, and statistics service | Week 3–4 |
| FR-6 | AI classification & triage endpoint (`/api/issues/analyze`) | Week 5–6 |
| NFR-3 | Authentication & role-based access control | Week 6–7 |
