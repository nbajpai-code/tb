"""Unit tests for tb_profiler."""

import math
import pytest

from tb_profiler import TaskRunMetric, profile_benchmark_run


def test_profile_benchmark_run_metrics() -> None:
    runs = [
        TaskRunMetric("t1", True, 1.2, 1000, 0.01),
        TaskRunMetric("t2", True, 2.5, 1500, 0.02),
        TaskRunMetric("t3", False, 8.0, 2500, 0.03),
        TaskRunMetric("t4", True, 3.1, 1000, 0.01),
    ]
    summary = profile_benchmark_run("frontier-v1", runs)
    assert summary.pass_rate == 0.75
    assert summary.p50_latency_sec == 2.5
    assert summary.p95_latency_sec == 8.0
    assert summary.tokens_per_passed_task == 2000.0
    assert abs(summary.cost_per_passed_task_usd - (0.07 / 3)) < 1e-4


def test_profile_zero_passes_inf_and_validation() -> None:
    res = profile_benchmark_run("m", [TaskRunMetric("t1", False, 1.0, 500, 0.01)])
    assert math.isinf(res.cost_per_passed_task_usd)
    with pytest.raises(ValueError):
        profile_benchmark_run("m", [])
