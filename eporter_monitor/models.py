from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass(frozen=True)
class Task:
    id: str
    status_key: str
    status_label: str
    task_time: datetime
    title: str = ""
    location: str = ""
    assignee: str = ""
    patient_or_note: str = ""
    raw_text: str = ""


@dataclass(frozen=True)
class DelayedTask(Task):
    delay_minutes: int = 0
    allowed_minutes: int = 0
    overdue_minutes: int = 0
    reason: str = ""

    def to_dict(self) -> dict:
        data = asdict(self)
        data["task_time"] = self.task_time.isoformat()
        return data
