"""Execution latency percentiles, token efficiency, and cost-per-pass benchmark profiler."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Dict, Sequence


@dataclass(frozen=True)
class TaskRunMetric:
    """Telemetry for a single benchmark task execution."""

    task_id: str
    passed: bool
    latency_sec: float
    total_tokens: int
    cost_usd: float


@dataclass(frozen=True)
class ProfilerSummary:
    """Aggregate latency, token efficiency, and cost-per-pass scorecard."""

    model_name: str
    total_tasks: int
    passed_tasks: int
    pass_rate: float
    p50_latency_sec: float
    p95_latency_sec: float
    p99_latency_sec: float
    tokens_per_passed_task: float
    cost_per_passed_task_usd: float
    total_cost_usd: float

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def _percentile(sorted_vals: Sequence[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, math.ceil((pct / 100.0) * len(sorted_vals)) - 1))
    return sorted_vals[idx]


def profile_benchmark_run(model_name: str, runs: Sequence[TaskRunMetric]) -> ProfilerSummary:
    """Compute P50/P95/P99 latency, token efficiency, and USD cost-per-passed-task."""
    if not model_name.strip():
        raise ValueError("model_name cannot be empty.")
    if not runs:
        raise ValueError("runs sequence cannot be empty.")

    latencies = sorted(r.latency_sec for r in runs)
    if latencies[0] < 0:
        raise ValueError("latency_sec must be non-negative.")

    passed = sum(1 for r in runs if r.passed)
    total_tokens = sum(r.total_tokens for r in runs)
    total_cost = sum(r.cost_usd for r in runs)
    tokens_per_pass = (total_tokens / passed) if passed > 0 else float("inf")
    cost_per_pass = (total_cost / passed) if passed > 0 else float("inf")

    return ProfilerSummary(
        model_name=model_name.strip(),
        total_tasks=len(runs),
        passed_tasks=passed,
        pass_rate=round(passed / len(runs), 4),
        p50_latency_sec=round(_percentile(latencies, 50), 3),
        p95_latency_sec=round(_percentile(latencies, 95), 3),
        p99_latency_sec=round(_percentile(latencies, 99), 3),
        tokens_per_passed_task=round(tokens_per_pass, 2) if passed > 0 else float("inf"),
        cost_per_passed_task_usd=round(cost_per_pass, 5) if passed > 0 else float("inf"),
        total_cost_usd=round(total_cost, 5),
    )
