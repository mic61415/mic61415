from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import STATUS_RULES, get_settings
from .rules import evaluate_delay
from .scraper import fetch_tasks

BASE_DIR = Path(__file__).resolve().parent
settings = get_settings()
app = FastAPI(title="E-Porter 延遲監測")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "refresh_seconds": settings.refresh_seconds,
            "rules": {key: rule.__dict__ | {"allowed": rule.total_allowed_minutes} for key, rule in STATUS_RULES.items()},
        },
    )


@app.get("/api/delays")
async def delays() -> JSONResponse:
    now = datetime.now(ZoneInfo(settings.timezone))
    try:
        tasks = await fetch_tasks(settings)
        delayed = [delay for task in tasks if (delay := evaluate_delay(task, now=now, timezone=settings.timezone))]
        groups = {key: [] for key in STATUS_RULES}
        for task in delayed:
            groups[task.status_key].append(task.to_dict())
        return JSONResponse(
            {
                "ok": True,
                "checked_at": now.isoformat(),
                "refresh_seconds": settings.refresh_seconds,
                "total": len(delayed),
                "groups": groups,
            }
        )
    except Exception as exc:  # API boundary: show monitor errors without crashing auto refresh.
        return JSONResponse(
            {
                "ok": False,
                "checked_at": now.isoformat(),
                "error": str(exc),
                "refresh_seconds": settings.refresh_seconds,
                "total": 0,
                "groups": {key: [] for key in STATUS_RULES},
            },
            status_code=503,
        )
