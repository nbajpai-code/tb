"""Zero-dependency Elo Pairwise Model Leaderboard Engine for Terminal Benchmarks (v1.3)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class PairwiseMatch:
    model_a: str
    model_b: str
    winner: str  # "a" | "b" | "tie"


def compute_elo_leaderboard(
    matches: Sequence[PairwiseMatch],
    initial_rating: float = 1500.0,
    k_factor: float = 32.0,
) -> Dict[str, Any]:
    """Compute Elo ratings and win/loss/tie records from head-to-head benchmark matches."""
    if not matches:
        raise ValueError("matches must not be empty")

    ratings: Dict[str, float] = {}
    stats: Dict[str, Dict[str, int]] = {}

    def _ensure(m: str) -> None:
        if m not in ratings:
            ratings[m] = initial_rating
            stats[m] = {"wins": 0, "losses": 0, "ties": 0}

    for match in matches:
        if match.winner not in ("a", "b", "tie"):
            raise ValueError(f"Invalid winner value: {match.winner!r}")
        _ensure(match.model_a)
        _ensure(match.model_b)

        ra, rb = ratings[match.model_a], ratings[match.model_b]
        ea = 1.0 / (1.0 + 10.0 ** ((rb - ra) / 400.0))
        eb = 1.0 - ea

        if match.winner == "a":
            sa, sb = 1.0, 0.0
            stats[match.model_a]["wins"] += 1
            stats[match.model_b]["losses"] += 1
        elif match.winner == "b":
            sa, sb = 0.0, 1.0
            stats[match.model_b]["wins"] += 1
            stats[match.model_a]["losses"] += 1
        else:
            sa, sb = 0.5, 0.5
            stats[match.model_a]["ties"] += 1
            stats[match.model_b]["ties"] += 1

        ratings[match.model_a] = ra + k_factor * (sa - ea)
        ratings[match.model_b] = rb + k_factor * (sb - eb)

    ranked: List[Dict[str, Any]] = []
    for idx, (model, elo) in enumerate(sorted(ratings.items(), key=lambda kv: (-kv[1], kv[0])), start=1):
        rec = stats[model]
        games = rec["wins"] + rec["losses"] + rec["ties"]
        win_rate = ((rec["wins"] + 0.5 * rec["ties"]) / max(games, 1)) * 100.0
        ranked.append(
            {
                "rank": idx,
                "model": model,
                "elo": round(elo, 2),
                "games": games,
                "win_rate_pct": round(win_rate, 2),
                **rec,
            }
        )

    core = {"match_count": len(matches), "model_count": len(ranked), "leaderboard": ranked}
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}
