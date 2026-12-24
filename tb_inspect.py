"""UK AISI Inspect AI JSON sample exporter for tb (v1.1.0)."""

from __future__ import annotations

import json
from typing import Sequence

from tb_cli import BenchmarkTask


def export_inspect_ai_samples(tasks: Sequence[BenchmarkTask]) -> str:
    """Export tasks as Inspect AI-compatible JSON sample records."""
    samples = [
        {
            "id": t.task_id,
            "input": t.instructions,
            "target": t.objective,
            "metadata": {
                "title": t.title,
                "category_id": t.category_id,
                "category": t.category,
                "test_case_count": len(t.test_cases),
            },
        }
        for t in tasks
    ]
    return json.dumps(samples, indent=2)
