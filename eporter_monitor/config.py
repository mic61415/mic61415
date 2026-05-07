from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


def load_env_file(path: str = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\'\""))


load_env_file()


@dataclass(frozen=True)
class StatusRule:
    """Delay rule for one E-Porter task status."""

    label: str
    grace_minutes: int
    max_delay_minutes: int

    @property
    def total_allowed_minutes(self) -> int:
        return self.grace_minutes + self.max_delay_minutes


STATUS_RULES: Mapping[str, StatusRule] = {
    "unassigned": StatusRule(label="未分派", grace_minutes=0, max_delay_minutes=10),
    "assigned": StatusRule(label="已分派", grace_minutes=10, max_delay_minutes=30),
    "running": StatusRule(label="執行中", grace_minutes=20, max_delay_minutes=60),
}

STATUS_ALIASES: Mapping[str, str] = {
    "未分派": "unassigned",
    "待分派": "unassigned",
    "已分派": "assigned",
    "已指派": "assigned",
    "已派工": "assigned",
    "執行中": "running",
    "進行中": "running",
}


@dataclass(frozen=True)
class Settings:
    site_url: str = os.getenv(
        "EPORTER_URL",
        "https://eporter.skh.org.tw/ePorterController_SKH/Pages/tasks.aspx",
    )
    username: str = os.getenv("EPORTER_USERNAME", "")
    password: str = os.getenv("EPORTER_PASSWORD", "")
    refresh_seconds: int = int(os.getenv("EPORTER_REFRESH_SECONDS", "180"))
    headless: bool = os.getenv("EPORTER_HEADLESS", "true").lower() not in {"0", "false", "no"}
    timezone: str = os.getenv("EPORTER_TIMEZONE", "Asia/Taipei")
    username_selector: str = os.getenv(
        "EPORTER_USERNAME_SELECTOR",
        "input[name='username'], input[name='UserName'], input[id*='UserName'], input[type='text']",
    )
    password_selector: str = os.getenv(
        "EPORTER_PASSWORD_SELECTOR",
        "input[name='password'], input[name='Password'], input[id*='Password'], input[type='password']",
    )
    login_button_selector: str = os.getenv(
        "EPORTER_LOGIN_BUTTON_SELECTOR",
        "input[type='submit'], button[type='submit'], input[id*='Login'], button[id*='Login']",
    )
    task_table_selector: str = os.getenv("EPORTER_TASK_TABLE_SELECTOR", "table")
    task_row_selector: str = os.getenv("EPORTER_TASK_ROW_SELECTOR", "tr")
    demo_mode: bool = os.getenv("EPORTER_DEMO_MODE", "false").lower() in {"1", "true", "yes"}


def get_settings() -> Settings:
    return Settings()
