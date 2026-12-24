"""Stats & DeepEval dataset exporter for Terminal LLM Benchmarking Tasks (tb v1.1.0)."""

from __future__ import annotations

from collections import Counter
import json
from typing import Any, Dict, Sequence

from tb_cli import BenchmarkTask


def compute_stats(tasks: Sequence[BenchmarkTask]) -> Dict[str, Any]:
    by_cat = Counter(t.category for t in tasks)
    total_cases = sum(len(t.test_cases) for t in tasks)
    return {
        "total_tasks": len(tasks),
        "total_categories": len(by_cat),
        "total_test_cases": total_cases,
        "by_category": dict(sorted(by_cat.items())),
    }


def export_deepeval_json(tasks: Sequence[BenchmarkTask]) -> str:
    """Export benchmark tasks as DeepEval-compatible golden dataset JSON."""
    goldens = [
        {
            "input": t.instructions,
            "expected_output": t.objective,
            "additional_metadata": {
                "task_id": t.task_id,
                "title": t.title,
                "category": t.category,
                "test_cases": t.test_cases,
            },
        }
        for t in tasks
    ]
    return json.dumps({"dataset": "tb-llm-benchmark", "goldens": goldens}, indent=2)
