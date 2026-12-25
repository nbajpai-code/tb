"""Tests for tb v1.3 unbiased pass@k estimator and cost-accuracy Pareto frontier."""

from __future__ import annotations

import pytest

from tb_pareto import ModelPoint, compute_pareto_frontier, estimate_pass_at_k


def test_pass_at_k_and_pareto_frontier() -> None:
    assert estimate_pass_at_k(n=10, c=0, k=1) == 0.0
    assert estimate_pass_at_k(n=10, c=10, k=5) == 1.0
    p1 = estimate_pass_at_k(n=10, c=3, k=1)
    p5 = estimate_pass_at_k(n=10, c=3, k=5)
    assert p5 > p1

    pts = [
        ModelPoint("small-fast", 78.0, 2.0, 210.0),
        ModelPoint("mid-balanced", 89.0, 8.0, 420.0),
        ModelPoint("expensive-weak", 82.0, 15.0, 700.0),
        ModelPoint("frontier-pro", 95.0, 25.0, 900.0),
    ]
    report = compute_pareto_frontier(pts)
    assert [m["model"] for m in report["pareto_frontier"]] == ["small-fast", "mid-balanced", "frontier-pro"]
    assert report["dominated_models"] == ["expensive-weak"]
    assert len(report["attestation_sha256"]) == 64

    with pytest.raises(ValueError):
        estimate_pass_at_k(n=5, c=1, k=6)
