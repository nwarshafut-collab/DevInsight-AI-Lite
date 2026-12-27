"""Entry point for the DevInsight AI Lite issue processor."""

from pathlib import Path

from processor import (
    build_issue_index,
    generate_summary,
    load_and_validate_issues,
    search_by_id,
    search_by_keyword,
    sort_by_priority,
)


def main() -> None:
    """Run the issue validation, search, sort, and summary workflow."""
    data_file = Path(__file__).resolve().parent.parent / "sample-data" / "issues.json"

    print("=== DevInsight AI Lite: Issue Processor ===\n")
    valid_issues, errors = load_and_validate_issues(data_file)

    print("--- Validation Errors (Rejected Records) ---")
    if errors:
        for err in errors:
            print(f"  [!] {err}")
    else:
        print("  None")

    print("\n--- Issues Sorted by Priority (High -> Low) ---")
    for issue in sort_by_priority(valid_issues):
        print(f"  [{issue.priority}] {issue.issue_id}: {issue.title} ({issue.status})")

    print("\n--- Search Tests ---")
    issue_index = build_issue_index(valid_issues)
    found = search_by_id(issue_index, "ISS-103")
    print(f"  Lookup 'ISS-103': {found}")

    missing = search_by_id(issue_index, "ISS-999")
    print(f"  Lookup 'ISS-999' (non-existent): {missing}")

    keyword_matches = search_by_keyword(valid_issues, "login")
    print(f"  Keyword search 'login': {keyword_matches}")

    print("\n--- Summary Report ---")
    summary = generate_summary(valid_issues, errors)
    for key, value in summary.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
