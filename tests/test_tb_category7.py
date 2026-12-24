from __future__ import annotations

from tb_cli import filter_tasks, parse_tasks, validate_tasks


def test_category_7_agentic_security_tasks_parse_and_validate():
    tasks = parse_tasks()
    assert validate_tasks(tasks) == []
    cat7 = filter_tasks(tasks, "7")
    assert len(cat7) == 3
    assert {t.task_id for t in cat7} == {"7.1", "7.2", "7.3"}
