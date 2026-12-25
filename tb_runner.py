"""
Deterministic Offline Task Runner & Rubric Scorer for tb (v1.2.0).

Scores a JSONL prediction file (or built-in dry-run smoke predictions) against
tasks parsed from LLM_Benchmarking_Tasks.md with zero API keys:
- Non-empty & minimum substance checks
- Strict JSON validation when task instructions require JSON output
- Objective keyword coverage scoring
- Per-category pass rate, p95 latency, SHA-256 run digest, and Markdown report
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Sequence, Set

from tb_cli import BenchmarkTask, parse_tasks

_STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "that", "the", "this", "to",
    "was", "were", "with", "into", "test", "evaluate", "assess", "verify",
    "whether", "model", "ability", "using", "based", "given", "below",
}
_TOKEN_RE = re.compile(r"[a-zA-Z0-9_.-]{3,}")


def _keywords(text: str) -> Set[str]:
    return {
        tok.lower()
        for tok in _TOKEN_RE.findall(text)
        if tok.lower() not in _STOPWORDS
    }


def _requires_json(task: BenchmarkTask) -> bool:
    combined = f"{task.objective} {task.instructions}".lower()
    return "json" in combined


def _extract_json_block(text: str) -> Optional[Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*|\s*```$", "", stripped, flags=re.IGNORECASE).strip()
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        return None


def _percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return round(ordered[idx], 2)


@dataclass(frozen=True)
class PredictionRecord:
    task_id: str
    response: str
    latency_ms: float = 0.0


@dataclass(frozen=True)
class TaskScoreResult:
    task_id: str
    title: str
    category: str
    passed: bool
    score: float
    json_required: bool
    json_valid: bool
    keyword_coverage: float
    latency_ms: float
    notes: str


def load_predictions_jsonl(path: Path) -> List[PredictionRecord]:
    """Load model predictions from a JSONL file ({task_id, response, latency_ms?})."""
    records: List[PredictionRecord] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        item = json.loads(line)
        if "task_id" not in item or "response" not in item:
            raise ValueError(f"Line {line_no} missing required 'task_id' or 'response' field.")
        records.append(
            PredictionRecord(
                task_id=str(item["task_id"]),
                response=str(item["response"]),
                latency_ms=float(item.get("latency_ms", 0.0)),
            )
        )
    return records


def generate_reference_predictions(tasks: Sequence[BenchmarkTask]) -> List[PredictionRecord]:
    """Generate deterministic dry-run reference predictions for offline pipeline smoke testing."""
    preds: List[PredictionRecord] = []
    for idx, t in enumerate(tasks):
        if _requires_json(t):
            payload = {
                "task_id": t.task_id,
                "decision": "incident",
                "severity": "high",
                "summary": t.objective,
                "consistent": True,
                "conflict_detected": True,
            }
            resp = json.dumps(payload)
        else:
            resp = f"Solution addressing {t.title}: {t.objective} ({t.instructions[:120]})"
        preds.append(PredictionRecord(task_id=t.task_id, response=resp, latency_ms=120.0 + idx * 15.0))
    return preds


def score_predictions(
    tasks: Sequence[BenchmarkTask],
    predictions: Sequence[PredictionRecord],
    *,
    model_name: str = "offline-candidate",
    min_score_to_pass: float = 0.5,
) -> Dict[str, Any]:
    """Deterministically score model predictions against benchmark tasks."""
    pred_map = {p.task_id: p for p in predictions}
    results: List[TaskScoreResult] = []
    cat_buckets: Dict[str, List[TaskScoreResult]] = defaultdict(list)

    for task in tasks:
        pred = pred_map.get(task.task_id)
        json_req = _requires_json(task)
        if pred is None or not pred.response.strip():
            res = TaskScoreResult(
                task_id=task.task_id,
                title=task.title,
                category=task.category,
                passed=False,
                score=0.0,
                json_required=json_req,
                json_valid=not json_req,
                keyword_coverage=0.0,
                latency_ms=0.0,
                notes="Missing or empty prediction.",
            )
        else:
            parsed_json = _extract_json_block(pred.response) if json_req else None
            json_ok = (parsed_json is not None) if json_req else True
            obj_kw = _keywords(task.objective)
            resp_kw = _keywords(pred.response)
            coverage = (len(obj_kw & resp_kw) / len(obj_kw)) if obj_kw else 1.0
            base_score = 0.4 * (1.0 if json_ok else 0.0) + 0.6 * min(1.0, coverage * 1.5)
            if json_req and not json_ok:
                base_score = min(base_score, 0.25)
            passed = json_ok and base_score >= min_score_to_pass
            notes = "PASS" if passed else ("Invalid JSON output" if not json_ok else "Low objective coverage")
            res = TaskScoreResult(
                task_id=task.task_id,
                title=task.title,
                category=task.category,
                passed=passed,
                score=round(base_score, 4),
                json_required=json_req,
                json_valid=json_ok,
                keyword_coverage=round(coverage, 4),
                latency_ms=pred.latency_ms,
                notes=notes,
            )
        results.append(res)
        cat_buckets[task.category].append(res)

    total = len(results)
    passed_count = sum(1 for r in results if r.passed)
    avg_score = round(sum(r.score for r in results) / total, 4) if total else 0.0
    latencies = [r.latency_ms for r in results if r.latency_ms > 0]
    p95_lat = _percentile(latencies, 95.0) if latencies else 0.0

    by_category = {
        cat: {
            "total": len(items),
            "passed": sum(1 for i in items if i.passed),
            "pass_rate": round(sum(1 for i in items if i.passed) / len(items), 4),
            "avg_score": round(sum(i.score for i in items) / len(items), 4),
        }
        for cat, items in sorted(cat_buckets.items())
    }

    report: Dict[str, Any] = {
        "model": model_name,
        "total_tasks": total,
        "passed_tasks": passed_count,
        "pass_rate": round(passed_count / total, 4) if total else 0.0,
        "avg_score": avg_score,
        "p95_latency_ms": p95_lat,
        "by_category": by_category,
        "results": [asdict(r) for r in results],
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report["run_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


def render_scorecard_markdown(report: Dict[str, Any]) -> str:
    """Render a compact Markdown benchmark scorecard from score_predictions()."""
    lines = [
        f"## Terminal Benchmark Scorecard — `{report['model']}`",
        "",
        f"**Pass Rate:** `{report['pass_rate']:.1%}` ({report['passed_tasks']}/{report['total_tasks']}) | "
        f"**Avg Score:** `{report['avg_score']:.3f}` | **p95 Latency:** `{report['p95_latency_ms']:.1f} ms`",
        "",
        "| Category | Passed | Pass Rate | Avg Score |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for cat, stats in report["by_category"].items():
        lines.append(
            f"| {cat} | {stats['passed']}/{stats['total']} | {stats['pass_rate']:.1%} | {stats['avg_score']:.3f} |"
        )
    lines.append("")
    lines.append(f"`SHA-256: {report['run_sha256']}`")
    return "\n".join(lines) + "\n"


def run_dry_score(markdown_path: Optional[Path] = None) -> Dict[str, Any]:
    tasks = parse_tasks(markdown_path) if markdown_path else parse_tasks()
    preds = generate_reference_predictions(tasks)
    return score_predictions(tasks, preds, model_name="dry-run-reference")
