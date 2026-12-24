"""Custom domain exceptions mapped to clean HTTP responses."""

class NotFoundError(Exception):
    """Raised when a requested database record does not exist."""

class RuleViolationError(Exception):
    """Raised when a business rule or state transition is violated."""