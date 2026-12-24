from __future__ import annotations

import json

from tb_cli import parse_tasks
from tb_inspect import export_inspect_ai_samples


def test_inspect_ai_exporter_produces_valid_samples():
    tasks = parse_tasks()
    samples = json.loads(export_inspect_ai_samples(tasks))
    assert len(samples) == len(tasks)
    assert samples[0]["id"] == tasks[0].task_id
    assert samples[0]["input"]
    assert samples[0]["target"]
