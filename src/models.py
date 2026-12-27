"""Data models for representing software issues."""


class Issue:
    """Represents a single software issue record."""

    def __init__(self, issue_id: str, title: str, priority: str, status: str) -> None:
        self.issue_id = issue_id
        self.title = title
        self.priority = priority
        self.status = status

    def __repr__(self) -> str:
        return (
            f"Issue(id={self.issue_id!r}, title={self.title!r}, "
            f"priority={self.priority!r}, status={self.status!r})"
        )
