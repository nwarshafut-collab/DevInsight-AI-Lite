# DevInsight AI Lite — Week 1: Python Foundations & Issue Processor

**Student Name:** nawar ammar
**GitHub Username:** nwarshafut-collab

## Project Overview
A modular Python command-line utility that loads software issue records from JSON, validates input data, detects duplicates and malformed entries, supports fast ID and keyword search, sorts issues by priority, and prints a summary report.

## Project Structure
- `src/models.py`: Defines the `Issue` class.
- `src/processor.py`: Contains validation, indexing, search, sorting, and summary functions.
- `src/main.py`: Entry point handling input/output and workflow execution.
- `sample-data/issues.json`: Sample dataset containing both valid and intentionally invalid records for testing.

## Setup & Run Instructions
1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate the virtual environment:
   - **Windows:** `venv\Scripts\activate`
   - **macOS/Linux:** `source venv/bin/activate`
3. Run the application:
   ```bash
   python src/main.py
   ```

## Time Complexity (Big-O) Note
- **Lookup by Issue ID (`search_by_id`):** Runs in **$O(1)$** average time complexity because issues are indexed into a Python `dict`

## Week 2: Requirements and System Design
- **Software Requirements Specification (SRS):** [docs/SRS.md](docs/SRS.md)
- **Prioritized Product Backlog & User Stories:** [docs/backlog.md](docs/backlog.md)
- **Entity-Relationship Diagram (ERD):** [docs/erd.md](docs/erd.md)
- **System Architecture & Use-Case View:** [docs/architecture.md](docs/architecture.md)
- **GitHub Project Board:** https://github.com/users/nwarshafut-collab/projects/1
-  (hash table) keyed by `issue_id`, avoiding an $O(n)$ linear scan over the list.
- **Duplicate Detection (`load_and_validate_issues`):** Uses a Python `set` (`seen_ids`) to check for duplicate IDs in **$O(1)$** average time per record, resulting in **$O(n)$** overall validation time.

## Week 3: Backend API & Relational Database
- **API & Database Documentation:** [docs/week03-api-docs.md](docs/week03-api-docs.md)
- **Backend Application:** `app/` (`main.py`, `database.py`, `models.py`, `schemas.py`, `errors.py`, `routers/`, `services/`)
- **Demo Seeding Script:** `scripts/seed_demo.py` (`python -m scripts.seed_demo --reset`)
- **Dependencies:** [requirements.txt](requirements.txt)

## Week 4: Full-Stack Web Application
- **Server-Rendered Pages (Jinja2 & Bootstrap 5):** Dashboard (`/`), Issues List & Filters (`/issues`), Issue Detail & Live Comments (`/issues/{id}`), Issue Form (`/issues/new`), and Projects (`/projects`).
- **Frontend Assets:** `app/templates/`, `app/static/css/app.css`, `app/static/js/` (`api.js`, `dashboard.js`, `issue_detail.js`, `issue_form.js`).
- **Page Router & Templating:** `app/routers/pages.py`, `app/templating.py`.

## Week 5: Data Science & Applied Machine Learning
- **Model Evaluation Card:** [docs/model_evaluation.md](docs/model_evaluation.md)
- **Dataset & Loader:** `data/issues_labeled.csv` (800 labeled reports) and `ml/dataset.py`
- **Training, Pipelines & Artifacts:** `ml/pipelines.py`, `ml/train.py`, `ml/artifacts/` (`category_model.joblib`, `metrics.json`, `confusion_matrix.png`, `misclassified.csv`)
- **CLI Prediction & Leakage Demo:** `ml/predict_cli.py`, `ml/leakage_demo.py`, and shared text helper `app/ml/text.py`
- **ML Dependencies:** [requirements-ml.txt](requirements-ml.txt)

## Week 6 — Intelligent Systems Integration & Secure Development
- **Authentication & Access Control**: Implemented Argon2id password hashing, JWT bearer tokens for the API, HttpOnly session cookies for web pages, and role/ownership-based authorization (`admin`, `member`, `viewer`).
- **AI Insights & Similarity Engine**: Integrated TF-IDF cosine similarity (`SimilarityIndex`) to detect duplicate candidates, suggest related issues, and provide real-time category predictions with confidence scores.
- **Security Hardening**: Added security response headers, input validation, open-redirect protection (`safe_next_path`), and secret management via `.env` (excluded from version control).

## Known limits
- **Stateless tokens**: Logging out clears the browser cookie, but an existing JWT remains valid until its expiration time (`access_token_minutes`) because there is no server-side token blocklist.
- **No rate limiting**: The login and registration endpoints do not currently throttle repeated failed attempts.
- **Open registration**: Anyone can create a new account through the registration page (assigned the `member` role by default) without admin approval or email verification.

## Week 7 — Testing, CI/CD, and Cloud Deployment
- **Live URL**: https://devinsight-ai-lite-2ngs.onrender.com
- **Automated Testing & Coverage**: Added an automated test suite with `pytest` (97 tests passing, >90% line coverage) covering authentication, role-based access control, AI similarity/insights, health checks, and web pages.
- **CI Pipeline (GitHub Actions)**: Configured `.github/workflows/ci.yml` to automatically run `ruff check` and `pytest --cov` on every push and pull request.
- **Cloud Deployment**: Deployed the FastAPI application to Render backed by a managed Neon PostgreSQL database, with structured JSON request logging, `/healthz` and `/readyz` probes, and environment-based secrets.
