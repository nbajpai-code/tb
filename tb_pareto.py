"""Zero-dependency Unbiased Pass@k Estimator & Cost-Accuracy Pareto Frontier (tb v1.3)."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence


def estimate_pass_at_k(n: int, c: int, k: int) -> float:
    """Exact unbiased pass@k estimator: 1 - comb(n - c, k) / comb(n, k)."""
    if n < 1 or k < 1 or k > n or c < 0 or c > n:
        raise ValueError("Require 1 <= k <= n and 0 <= c <= n")
    if n - c < k:
        return 1.0
    return round(1.0 - (math.comb(n - c, k) / float(math.comb(n, k))), 6)


@dataclass(frozen=True)
class ModelPoint:
    model: str
    accuracy_pct: float
    cost_per_1k_tasks_usd: float
    p95_latency_ms: float


def compute_pareto_frontier(points: Sequence[ModelPoint]) -> Dict[str, Any]:
    """Identify Pareto-optimal models (maximize accuracy, minimize cost)."""
    if not points:
        raise ValueError("points must not be empty")

    frontier: List[Dict[str, Any]] = []
    dominated: List[str] = []

    for p in points:
        is_dominated = any(
            other.model != p.model
            and other.accuracy_pct >= p.accuracy_pct
            and other.cost_per_1k_tasks_usd <= p.cost_per_1k_tasks_usd
            and (other.accuracy_pct > p.accuracy_pct or other.cost_per_1k_tasks_usd < p.cost_per_1k_tasks_usd)
            for other in points
        )
        if is_dominated:
            dominated.append(p.model)
        else:
            frontier.append(asdict(p))

    frontier.sort(key=lambda row: row["cost_per_1k_tasks_usd"])
    core = {
        "total_models": len(points),
        "frontier_count": len(frontier),
        "pareto_frontier": frontier,
        "dominated_models": sorted(dominated),
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}
