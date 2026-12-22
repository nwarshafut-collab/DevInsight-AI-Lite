# Entity-Relationship Diagram (ERD) — DevInsight AI Lite

## Entities, Keys, and Relationships

```mermaid
erDiagram
    USERS ||--o{ ISSUES : reports
    USERS |o--o{ ISSUES : "is assigned"
    USERS ||--o{ COMMENTS : writes
    PROJECTS ||--o{ ISSUES : contains
    ISSUES ||--o{ COMMENTS : has
    ISSUES |o--o{ ISSUES : "is duplicate of"

    USERS {
        int id PK
        string username
        string email
        string role
        datetime created_at
    }

    PROJECTS {
        int id PK
        string name
        string description
        datetime created_at
    }

    ISSUES {
        int id PK
        string title
        string description
        string category
        string priority
        string status
        int reporter_id FK
        int assignee_id FK
        int project_id FK
        int duplicate_of_id FK
        datetime created_at
    }

    COMMENTS {
        int id PK
        string body
        int issue_id FK
        int author_id FK
        datetime created_at
    }
```

## Design Notes
- **`assignee_id` is optional (`|o--o{`)**: A newly reported issue often has no owner until triaged.
- **`duplicate_of_id` is optional (`|o--o{`)**: Allows linking duplicate bug reports back to an original issue without deleting historical data.
