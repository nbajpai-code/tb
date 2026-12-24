import json

from tb_cli import (
    DEFAULT_TASKS_FILE,
    export_jsonl,
    export_promptfoo_yaml,
    filter_tasks,
    parse_tasks,
    validate_tasks,
)


def test_parse_all_benchmark_tasks():
    tasks = parse_tasks(DEFAULT_TASKS_FILE)
    assert len(tasks) == 16
    categories = {t.category_id for t in tasks}
    assert categories == {"1", "2", "3", "4", "5", "6"}


def test_validate_tasks_passes():
    tasks = parse_tasks(DEFAULT_TASKS_FILE)
    assert validate_tasks(tasks) == []


def test_filter_tasks_by_category():
    tasks = parse_tasks(DEFAULT_TASKS_FILE)
    reasoning = filter_tasks(tasks, "reasoning")
    assert len(reasoning) == 3
    assert all(t.category_id == "3" for t in reasoning)


def test_export_jsonl_and_promptfoo():
    tasks = parse_tasks(DEFAULT_TASKS_FILE)[:2]
    jsonl_lines = export_jsonl(tasks).splitlines()
    assert len(jsonl_lines) == 2
    first = json.loads(jsonl_lines[0])
    assert first["task_id"] == "1.1"
    assert len(first["test_cases"]) >= 1

    yaml_out = export_promptfoo_yaml(tasks)
    assert "tests:" in yaml_out
    assert "1.1 Python Function Generation" in yaml_out
