from __future__ import annotations

from tb_cli import filter_tasks, parse_tasks, validate_tasks


def test_category_8_rag_and_eval_tasks_parse_and_validate():
    tasks = parse_tasks()
    assert validate_tasks(tasks) == []
    cat8 = filter_tasks(tasks, "8")
    assert len(cat8) == 3
    ids = {t.task_id for t in cat8}
    assert ids == {"8.1", "8.2", "8.3"}
    assert all(len(t.test_cases) == 2 for t in cat8)
