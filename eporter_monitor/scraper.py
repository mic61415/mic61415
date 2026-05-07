from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from playwright.async_api import async_playwright

from .config import Settings, STATUS_RULES
from .models import Task
from .parser import parse_tasks


async def fetch_tasks(settings: Settings) -> list[Task]:
    if settings.demo_mode:
        return demo_tasks(settings)
    if not settings.username or not settings.password:
        raise RuntimeError("請先設定 EPORTER_USERNAME 與 EPORTER_PASSWORD 環境變數。")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=settings.headless)
        page = await browser.new_page(locale="zh-TW", timezone_id=settings.timezone)
        try:
            await page.goto(settings.site_url, wait_until="domcontentloaded", timeout=60_000)
            if await page.locator(settings.username_selector).count() > 0:
                await page.locator(settings.username_selector).first.fill(settings.username)
            if await page.locator(settings.password_selector).count() > 0:
                await page.locator(settings.password_selector).first.fill(settings.password)
            if await page.locator(settings.login_button_selector).count() > 0:
                await page.locator(settings.login_button_selector).first.click()
            else:
                await page.keyboard.press("Enter")
            await page.wait_for_load_state("networkidle", timeout=60_000)
            await page.goto(settings.site_url, wait_until="networkidle", timeout=60_000)
            html = await page.content()
        finally:
            await browser.close()

    now = datetime.now(ZoneInfo(settings.timezone))
    return parse_tasks(html, now=now, timezone=settings.timezone, row_selector=settings.task_row_selector)


def demo_tasks(settings: Settings) -> list[Task]:
    tz = ZoneInfo(settings.timezone)
    now = datetime.now(tz)
    return [
        Task("D-001", "unassigned", STATUS_RULES["unassigned"].label, now - timedelta(minutes=14), "傳送檢體", "急診", "", "示範資料"),
        Task("D-002", "assigned", STATUS_RULES["assigned"].label, now - timedelta(minutes=48), "推床", "3F 病房", "王員", "示範資料"),
        Task("D-003", "running", STATUS_RULES["running"].label, now - timedelta(minutes=92), "病患檢查", "放射科", "陳員", "示範資料"),
        Task("OK-001", "unassigned", STATUS_RULES["unassigned"].label, now - timedelta(minutes=4), "正常任務", "門診", "", "不會顯示"),
    ]
