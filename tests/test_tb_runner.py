from __future__ import annotations

import json
from pathlib import Path

from tb_cli import parse_tasks
from tb_runner import (
    PredictionRecord,
    generate_reference_predictions,
    load_predictions_jsonl,
    render_scorecard_markdown,
    run_dry_score,
    score_predictions,
)


def test_dry_run_reference_scoring_and_markdown_scorecard():
    report = run_dry_score()
    assert report["total_tasks"] >= 19
    assert report["pass_rate"] == 1.0
    assert report["avg_score"] >= 0.9
    assert len(report["run_sha256"]) == 64

    md = render_scorecard_markdown(report)
    assert "## Terminal Benchmark Scorecard" in md
    assert "SHA-256:" in md


def test_runner_catches_invalid_json_and_missing_predictions(tmp_path: Path):
    tasks = parse_tasks()
    json_task = next(t for t in tasks if "json" in f"{t.objective} {t.instructions}".lower())

    pred_file = tmp_path / "preds.jsonl"
    pred_file.write_text(
        json.dumps({"task_id": json_task.task_id, "response": "not valid json", "latency_ms": 200.0})
        + "\n",
        encoding="utf-8",
    )
    loaded = load_predictions_jsonl(pred_file)
    assert len(loaded) == 1

    report = score_predictions([json_task], loaded, model_name="broken-model")
    assert report["passed_tasks"] == 0
    assert report["results"][0]["json_required"] is True
    assert report["results"][0]["json_valid"] is False

    # Empty prediction fails
    empty_report = score_predictions([json_task], [PredictionRecord(json_task.task_id, "")])
    assert empty_report["passed_tasks"] == 0
