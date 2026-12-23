"""Seed the SQLite database with realistic demo users, projects, and issues."""

import argparse
from app.database import Base, SessionLocal, engine
from app.models import Comment, Issue, Project, User

def seed(reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        if db.query(User).count() > 0:
            print("Database already contains data. Use --reset to recreate.")
            return

        users = [
            User(full_name="Nawar Ammar", email="nawar@devinsight.local", role="admin"),
            User(full_name="Sara Al-Mansoor", email="sara@devinsight.local", role="developer"),
            User(full_name="Omar Haddad", email="omar@devinsight.local", role="developer"),
            User(full_name="Lina Khoury", email="lina@devinsight.local", role="qa"),
        ]
        db.add_all(users)
        db.flush()

        projects = [
            Project(key="CORE", name="Core Backend API", description="Main API and database layer"),
            Project(key="WEB", name="Web Dashboard", description="Frontend issue triage UI"),
            Project(key="AI", name="AI Triage Engine", description="Automated issue classification"),
        ]
        db.add_all(projects)
        db.flush()

        categories = ["bug", "feature", "performance", "security", "docs"]
        priorities = ["low", "medium", "high", "critical"]
        statuses = ["open", "in_progress", "resolved", "closed"]

        issues: list[Issue] = []
        for idx in range(1, 61):
            project = projects[(idx - 1) % len(projects)]
            reporter = users[(idx - 1) % len(users)]
            assignee = users[idx % len(users)] if idx % 4 != 0 else None
            issues.append(
                Issue(
                    project_id=project.id,
                    reporter_id=reporter.id,
                    assignee_id=assignee.id if assignee else None,
                    title=f"[{project.key}-{idx:03d}] Sample issue #{idx} for {categories[idx % 5]}",
                    description=f"Detailed description and reproduction steps for issue #{idx}.",
                    category=categories[idx % len(categories)],
                    priority=priorities[idx % len(priorities)],
                    status=statuses[idx % len(statuses)],
                )
            )
        db.add_all(issues)
        db.flush()

        db.add(
            Comment(
                issue_id=issues[0].id,
                author_id=users[1].id,
                body="Reproduced on staging environment; investigating root cause.",
            )
        )
        db.commit()
        print(f"Seeded {len(users)} users, {len(projects)} projects, {len(issues)} issues.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed demo data into SQLite.")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate all tables first.")
    args = parser.parse_args()
    seed(reset=args.reset)