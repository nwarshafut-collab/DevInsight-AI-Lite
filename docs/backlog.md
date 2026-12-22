# Prioritized Product Backlog — DevInsight AI Lite

## Epic: Issue Tracking & Triage

**US-1: Report an issue.** As a reporter, I want to submit a new issue with a title, description, category, and priority, so that the team can track and resolve it.
- Given I am a logged-in user on the new issue form, when I submit valid issue details, then the system saves the issue and returns HTTP 201 with the created record.
- Given I submit an issue with an empty title or invalid priority, when the server validates the request, then it rejects the submission with HTTP 422 and a clear error detail.

**US-2: Find and filter issues.** As a user, I want to search issues by keyword and filter by status or priority in pages of 20 items, so that I can quickly locate relevant work.
- Given there are matching issues in the database, when I filter by status or search a keyword, then the system returns only the matching records.
- Given more than 20 matches exist, when I open the issue list, then I see one page of 20 items and navigation links to move between pages.

**US-3: Track progress.** As an assignee, I want to update an issue's status (`open`, `in_progress`, `resolved`, `closed`), so that everyone can see where it stands.
- Given I am the assignee or reporter of an issue, when I change its status to `in_progress`, then the updated status is saved and visible to all users.
- Given I am neither the reporter nor the assignee, when I try to edit an issue, then I am refused with HTTP 403.

## Epic: Collaboration & Organization

**US-4: Discuss an issue.** As a team member, I want to post comments on an issue, so that we can share debugging notes and updates.
- Given an existing issue ID, when I post a non-empty comment, then the comment is attached to the issue with my user ID and timestamp.

**US-5: Group issues by project.** As a project lead, I want to assign issues to specific projects, so that work across multiple repositories stays organized.
- Given a valid project ID, when I create or update an issue with that project ID, then the issue appears under that project's backlog.

## Epic: AI Assistance

**US-6: AI category and priority suggestion.** As a reporter, I want the system to suggest a category and priority from my issue description, so that triage is faster.
- Given I enter an issue title and description and click analyze, when the model responds with a confidence score of 0.70 or higher, then the suggested category and priority are pre-filled.
- Given the model responds with a confidence score below 0.70, when the suggestion is displayed, then the UI labels it as low confidence and lets me choose a different category manually.
