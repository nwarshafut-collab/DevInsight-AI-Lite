"""Core processing logic for loading, validating, searching, and summarizing issues."""

import json
from pathlib import Path

from models import Issue

VALID_PRIORITIES = {"High", "Medium", "Low"}
VALID_STATUSES = {"Open", "Closed"}
PRIORITY_RANK = {"High": 1, "Medium": 2, "Low": 3}


def load_and_validate_issues(file_path: Path) -> tuple[list[Issue], list[str]]:
    """Load issues from a JSON file and separate valid records from invalid ones."""
    valid_issues: list[Issue] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    try:
        raw_text = file_path.read_text(encoding="utf-8")
        records = json.loads(raw_text)
    except FileNotFoundError:
        return [], [f"File not found: {file_path}"]
    except json.JSONDecodeError as exc:
        return [], [f"Invalid JSON format: {exc}"]

    if not isinstance(records, list):
        return [], ["Expected a JSON list of issue objects."]

    for index, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            errors.append(f"Record #{index}: Not a valid dictionary object.")
            continue

        issue_id = str(item.get("id", "")).strip()
        title = str(item.get("title", "")).strip()
        priority = str(item.get("priority", "")).strip()
        status = str(item.get("status", "")).strip()

        if not issue_id:
            errors.append(f"Record #{index}: Missing issue ID.")
            continue
        if issue_id in seen_ids:
            errors.append(f"Record #{index} ({issue_id}): Duplicate issue ID.")
            continue
        if not title:
            errors.append(f"Record #{index} ({issue_id}): Title cannot be empty.")
            continue
        if priority not in VALID_PRIORITIES:
            errors.append(
                f"Record #{index} ({issue_id}): Invalid priority '{priority}'. "
                f"Expected one of {sorted(VALID_PRIORITIES)}."
            )
            continue
        if status not in VALID_STATUSES:
            errors.append(
                f"Record #{index} ({issue_id}): Invalid status '{status}'. "
                f"Expected one of {sorted(VALID_STATUSES)}."
            )
            continue

        seen_ids.add(issue_id)
        valid_issues.append(Issue(issue_id, title, priority, status))

    return valid_issues, errors


def build_issue_index(issues: list[Issue]) -> dict[str, Issue]:
    """Build a dictionary mapping issue_id -> Issue for O(1) lookup."""
    return {issue.issue_id: issue for issue in issues}


def search_by_id(issue_index: dict[str, Issue], issue_id: str) -> Issue | None:
    """Find an issue by its ID in O(1) average time."""
    return issue_index.get(issue_id.strip())


def search_by_keyword(issues: list[Issue], keyword: str) -> list[Issue]:
    """Return all issues whose title contains the given keyword (case-insensitive)."""
    term = keyword.strip().lower()
    return [issue for issue in issues if term in issue.title.lower()]


def sort_by_priority(issues: list[Issue]) -> list[Issue]:
    """Return a new list of issues sorted from High to Low priority."""
    return sorted(issues, key=lambda issue: PRIORITY_RANK.get(issue.priority, 99))


def generate_summary(valid_issues: list[Issue], errors: list[str]) -> dict[str, int]:
    """Compute summary counts for valid and rejected issue records."""
    open_count = sum(1 for issue in valid_issues if issue.status == "Open")
    closed_count = sum(1 for issue in valid_issues if issue.status == "Closed")
    high_priority_count = sum(1 for issue in valid_issues if issue.priority == "High")

    return {
        "total_valid": len(valid_issues),
        "total_rejected": len(errors),
        "open_issues": open_count,
        "closed_issues": closed_count,
        "high_priority": high_priority_count,
    }
