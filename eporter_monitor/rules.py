from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from .config import STATUS_RULES
from .models import DelayedTask, Task


def evaluate_delay(task: Task, *, now: datetime, timezone: str) -> DelayedTask | None:
    """Return delay information only when a task exceeds its status rule."""
    rule = STATUS_RULES.get(task.status_key)
    if rule is None:
        return None

    tz = ZoneInfo(timezone)
    task_time = task.task_time
    if task_time.tzinfo is None:
        task_time = task_time.replace(tzinfo=tz)
    now = now.astimezone(tz) if now.tzinfo else now.replace(tzinfo=tz)

    delay_minutes = max(0, int((now - task_time).total_seconds() // 60))
    allowed = rule.total_allowed_minutes
    if delay_minutes <= allowed:
        return None

    return DelayedTask(
        **{**task.__dict__, "task_time": task_time},
        delay_minutes=delay_minutes,
        allowed_minutes=allowed,
        overdue_minutes=delay_minutes - allowed,
        reason=f"{rule.label}任務已等待 {delay_minutes} 分鐘，超過允許 {allowed} 分鐘（寬限 {rule.grace_minutes} + 上限 {rule.max_delay_minutes}）。",
    )
