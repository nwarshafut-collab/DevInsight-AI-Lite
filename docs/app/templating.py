from datetime import datetime
from fastapi.templating import Jinja2Templates

STATUS_LABELS = {"open": "Open", "in_progress": "In progress", "resolved": "Resolved", "closed": "Closed"}
PRIORITY_LABELS = {"low": "Low", "medium": "Medium", "high": "High", "critical": "Critical"}
CATEGORY_LABELS = {"bug": "Bug", "feature": "Feature", "performance": "Performance", "security": "Security", "documentation": "Documentation"}

def format_datetime(value: datetime | None) -> str:
    return value.strftime("%d %b %Y, %H:%M") if value else ""

templates = Jinja2Templates(directory="app/templates")
templates.env.filters["datetime"] = format_datetime
templates.env.policies["json.dumps_kwargs"] = {"sort_keys": False}
templates.env.globals.update(STATUS_LABELS=STATUS_LABELS, CATEGORY_LABELS=CATEGORY_LABELS, PRIORITY_LABELS=PRIORITY_LABELS)