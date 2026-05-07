from datetime import datetime
from zoneinfo import ZoneInfo

from eporter_monitor.parser import parse_tasks
from eporter_monitor.rules import evaluate_delay


def test_parse_and_filter_delayed_tasks():
    now = datetime(2026, 5, 7, 10, 0, tzinfo=ZoneInfo("Asia/Taipei"))
    html = """
    <table>
      <tr><td>任務:A1</td><td>未分派</td><td>2026/05/07 09:45</td><td>急診</td></tr>
      <tr><td>任務:A2</td><td>已分派</td><td>2026/05/07 09:30</td><td>病房</td></tr>
      <tr><td>任務:A3</td><td>執行中</td><td>2026/05/07 08:39</td><td>放射科</td></tr>
    </table>
    """
    tasks = parse_tasks(html, now=now, timezone="Asia/Taipei")
    delayed = [delay for task in tasks if (delay := evaluate_delay(task, now=now, timezone="Asia/Taipei"))]

    assert [task.id for task in delayed] == ["A1", "A3"]
    assert delayed[0].overdue_minutes == 5
    assert delayed[1].overdue_minutes == 1
