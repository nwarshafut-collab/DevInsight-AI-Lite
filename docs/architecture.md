# System Architecture & Use-Case View — DevInsight AI Lite

## 1. Use-Case Diagram

```mermaid
flowchart LR
    Reporter([Reporter])
    Assignee([Assignee / Developer])
    Admin([Administrator])

    subgraph DevInsight AI Lite
        UC1((Submit New Issue))
        UC2((Search & Filter Issues))
        UC3((Update Issue Status))
        UC4((Add Comment))
        UC5((Request AI Triage Suggestion))
        UC6((Manage Projects & Users))
    end

    Reporter --> UC1
    Reporter --> UC2
    Reporter --> UC4
    Reporter --> UC5

    Assignee --> UC2
    Assignee --> UC3
    Assignee --> UC4

    Admin --> UC3
    Admin --> UC6
```

## 2. System Architecture (Container & Boundary View)

```mermaid
flowchart TB
    Browser["Web Browser (HTML / JS UI)"]

    subgraph Backend["Backend Server (FastAPI / Python)"]
        API["REST API Layer (Routers & Validation)"]
        Service["Domain Services (Search, Sort, Stats, Triage)"]
        Domain["Core Models & Rules (models.py - Zero External Imports)"]
    end

    DB[("Relational Database (SQLite / PostgreSQL)")]
    AI["AI Triage Model / Classifier Service"]

    Browser -->|"1. HTTP/JSON Request (GET/POST/PATCH)"| API
    API -->|"2. Validate & Delegate"| Service
    Service -->|"3. Use Domain Entities"| Domain
    Service -->|"4. Read / Write Records (SQL)"| DB
    DB -->|"5. Query Results"| Service
    Service -->|"6. Request Category & Confidence"| AI
    AI -->|"7. Suggested Priority & Category"| Service
    Service -->|"8. Structured Response"| API
    API -->|"9. HTTP Status + JSON Payload"| Browser
```

## Architectural Decisions
- **Clean Architecture Boundary:** Core domain entities (`models.py`) sit at the center with zero dependencies on FastAPI, SQL, or CLI libraries, allowing business rules to be tested independently.
- **Stateless REST API:** Communication between the browser and backend uses standard HTTP methods and JSON payloads, enabling future mobile or CLI clients to reuse the same endpoints.
