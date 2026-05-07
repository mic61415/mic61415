from __future__ import annotations

import re
from datetime import datetime
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from .config import STATUS_ALIASES, STATUS_RULES
from .models import Task

TIME_PATTERNS = [
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%m/%d %H:%M",
    "%H:%M",
]


class TaskRowParser(HTMLParser):
    """Small table-row text extractor to avoid requiring parser packages at runtime."""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[list[str]] = []
        self._in_row = False
        self._in_cell = False
        self._current_row: list[str] = []
        self._current_cell: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "tr":
            self._in_row = True
            self._current_row = []
        elif self._in_row and tag.lower() in {"td", "th"}:
            self._in_cell = True
            self._current_cell = []

    def handle_data(self, data: str) -> None:
        if self._in_cell:
            self._current_cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        lowered = tag.lower()
        if lowered in {"td", "th"} and self._in_cell:
            text = " ".join(part.strip() for part in self._current_cell if part.strip())
            self._current_row.append(text)
            self._in_cell = False
            self._current_cell = []
        elif lowered == "tr" and self._in_row:
            if self._current_row:
                self.rows.append(self._current_row)
            self._in_row = False
            self._current_row = []


def normalize_status(text: str) -> tuple[str, str] | None:
    for label, key in STATUS_ALIASES.items():
        if label in text:
            return key, STATUS_RULES[key].label
    return None


def parse_task_time(text: str, *, now: datetime, timezone: str) -> datetime | None:
    tz = ZoneInfo(timezone)
    candidates = re.findall(r"\d{4}[/-]\d{1,2}[/-]\d{1,2}\s+\d{1,2}:\d{2}(?::\d{2})?|\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}|\b\d{1,2}:\d{2}\b", text)
    for candidate in candidates:
        for pattern in TIME_PATTERNS:
            try:
                parsed = datetime.strptime(candidate, pattern)
            except ValueError:
                continue
            if pattern == "%H:%M":
                parsed = parsed.replace(year=now.year, month=now.month, day=now.day)
            elif pattern == "%m/%d %H:%M":
                parsed = parsed.replace(year=now.year)
            return parsed.replace(tzinfo=tz)
    return None


def pick_field(cells: list[str], patterns: tuple[str, ...], default_index: int | None = None) -> str:
    for cell in cells:
        if any(pattern in cell for pattern in patterns):
            return cell
    if default_index is not None and len(cells) > default_index:
        return cells[default_index]
    return ""


def parse_tasks(html: str, *, now: datetime, timezone: str, row_selector: str = "tr") -> list[Task]:
    """Parse E-Porter task rows with defensive heuristics for ASP.NET table markup."""
    parser = TaskRowParser()
    parser.feed(html)
    rows = parser.rows
    tasks: list[Task] = []

    for index, cells in enumerate(rows):
        row_text = " ".join(cells)
        if not row_text:
            continue

        status = normalize_status(row_text)
        if status is None:
            continue

        task_time = parse_task_time(row_text, now=now, timezone=timezone)
        if task_time is None:
            continue

        status_key, status_label = status
        task_id_match = re.search(r"(?:任務|單號|編號|ID)[:：#\s]*([A-Za-z0-9_-]+)", row_text, re.IGNORECASE)
        task_id = task_id_match.group(1) if task_id_match else f"row-{index + 1}"

        tasks.append(
            Task(
                id=task_id,
                status_key=status_key,
                status_label=status_label,
                task_time=task_time,
                title=pick_field(cells, ("任務", "工作", "檢查", "傳送"), 0),
                location=pick_field(cells, ("樓", "病房", "站", "室")),
                assignee=pick_field(cells, ("員", "工", "porter", "Porter")),
                patient_or_note=pick_field(cells, ("備註", "病人", "床")),
                raw_text=row_text,
            )
        )

    return tasks
