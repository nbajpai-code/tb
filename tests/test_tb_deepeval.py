from __future__ import annotations

import json

from tb_cli import parse_tasks
from tb_exporters import compute_stats, export_deepeval_json


def test_tb_stats_and_deepeval_exporter():
    tasks = parse_tasks()
    stats = compute_stats(tasks)
    assert stats["total_tasks"] >= 16
    assert stats["total_categories"] >= 6
    assert stats["total_test_cases"] >= 29

    exported = json.loads(export_deepeval_json(tasks))
    assert exported["dataset"] == "tb-llm-benchmark"
    assert len(exported["goldens"]) == len(tasks)
    assert "input" in exported["goldens"][0]
    assert "expected_output" in exported["goldens"][0]
