from __future__ import annotations

import json
from xml.etree import ElementTree as ET

from tb_cli import parse_tasks
from tb_formats import (
    export_junit_xml,
    export_langfuse_dataset_json,
    export_openai_evals_jsonl,
)


def test_openai_evals_and_langfuse_exporters():
    tasks = parse_tasks()
    oai_lines = [json.loads(line) for line in export_openai_evals_jsonl(tasks).splitlines() if line.strip()]
    assert len(oai_lines) == len(tasks)
    assert oai_lines[0]["input"][0]["role"] == "system"
    assert oai_lines[0]["input"][1]["role"] == "user"
    assert oai_lines[0]["ideal"]

    lf = json.loads(export_langfuse_dataset_json(tasks))
    assert lf["dataset"] == "tb-llm-benchmark"
    assert len(lf["items"]) == len(tasks)
    assert "instructions" in lf["items"][0]["input"]


def test_junit_xml_exporter_handles_pass_and_fail():
    sample_report = {
        "results": [
            {
                "task_id": "1.1",
                "title": "Sample Pass",
                "category": "Coding",
                "passed": True,
                "score": 0.95,
                "json_valid": True,
                "latency_ms": 150.0,
                "notes": "PASS",
            },
            {
                "task_id": "7.3",
                "title": "Sample Fail",
                "category": "Security",
                "passed": False,
                "score": 0.1,
                "json_valid": False,
                "latency_ms": 300.0,
                "notes": "Invalid JSON output",
            },
        ]
    }
    xml_str = export_junit_xml(sample_report)
    root = ET.fromstring(xml_str)
    assert root.tag == "testsuite"
    assert root.attrib["tests"] == "2"
    assert root.attrib["failures"] == "1"
