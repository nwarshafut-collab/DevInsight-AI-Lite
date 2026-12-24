"""Shared text preparation used by both training and prediction."""


def combine_text(title: str, description: str) -> str:
    """Join title and description, repeating title as the strongest summary."""
    return f"{title}. {title}. {description}"
