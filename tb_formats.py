"""
Additional evaluation dataset exporters & JUnit XML CI reporter for tb (v1.2.0):
- OpenAI Evals chat-completion JSONL exporter
- Langfuse Dataset Items JSON exporter
- JUnit XML reporter for CI test-result dashboards
"""

from __future__ import annotations

import json
from typing import Any, Dict, Sequence
from xml.etree import ElementTree as ET

from tb_cli import BenchmarkTask


def export_openai_evals_jsonl(tasks: Sequence[BenchmarkTask]) -> str:
    """Export tasks as OpenAI Evals chat JSONL ({input: [...], ideal: ...})."""
    lines = []
    for t in tasks:
        record = {
            "input": [
                {
                    "role": "system",
                    "content": f"You are being evaluated on category '{t.category}' ({t.task_id}: {t.title}).",
                },
                {"role": "user", "content": t.instructions},
            ],
            "ideal": t.objective,
            "metadata": {
                "task_id": t.task_id,
                "category_id": t.category_id,
                "category": t.category,
                "test_cases": t.test_cases,
            },
        }
        lines.append(json.dumps(record, ensure_ascii=False))
    return "\n".join(lines)


def export_langfuse_dataset_json(
    tasks: Sequence[BenchmarkTask], *, dataset_name: str = "tb-llm-benchmark"
) -> str:
    """Export tasks as Langfuse Dataset Items JSON ready for SDK/API upload."""
    items = [
        {
            "datasetName": dataset_name,
            "input": {"task_id": t.task_id, "title": t.title, "instructions": t.instructions},
            "expectedOutput": {"objective": t.objective, "test_cases": t.test_cases},
            "metadata": {"category_id": t.category_id, "category": t.category},
        }
        for t in tasks
    ]
    return json.dumps({"dataset": dataset_name, "items": items}, indent=2, ensure_ascii=False)


def export_junit_xml(report: Dict[str, Any], *, suite_name: str = "tb-llm-benchmark") -> str:
    """Render a score_predictions() report as standard JUnit XML for CI pipelines."""
    results = report.get("results") or []
    failures = sum(1 for r in results if not r.get("passed"))
    suite = ET.Element(
        "testsuite",
        attrib={
            "name": suite_name,
            "tests": str(len(results)),
            "failures": str(failures),
            "errors": "0",
        },
    )
    for r in results:
        tc = ET.SubElement(
            suite,
            "testcase",
            attrib={
                "classname": f"{suite_name}.{r.get('category', 'general')}",
                "name": f"{r.get('task_id')} {r.get('title')}",
                "time": f"{float(r.get('latency_ms', 0.0)) / 1000.0:.4f}",
            },
        )
        if not r.get("passed"):
            fail_el = ET.SubElement(
                tc,
                "failure",
                attrib={
                    "message": str(r.get("notes") or "Task failed deterministic rubric"),
                    "type": "BenchmarkTaskFailure",
                },
            )
            fail_el.text = f"score={r.get('score')} json_valid={r.get('json_valid')}"

    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(suite, encoding="unicode") + "\n"
