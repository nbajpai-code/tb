"""Tests for tb v1.3 Elo pairwise benchmark leaderboard engine."""

from __future__ import annotations

import pytest

from tb_leaderboard import PairwiseMatch, compute_elo_leaderboard


def test_elo_leaderboard_ranking_and_attestation() -> None:
    matches = [
        PairwiseMatch("model-alpha", "model-beta", "a"),
        PairwiseMatch("model-alpha", "model-gamma", "a"),
        PairwiseMatch("model-beta", "model-gamma", "a"),
        PairwiseMatch("model-alpha", "model-beta", "tie"),
    ]
    report = compute_elo_leaderboard(matches)
    assert report["model_count"] == 3
    assert [row["model"] for row in report["leaderboard"]] == ["model-alpha", "model-beta", "model-gamma"]
    assert report["leaderboard"][0]["elo"] > report["leaderboard"][1]["elo"] > report["leaderboard"][2]["elo"]
    assert len(report["attestation_sha256"]) == 64


def test_invalid_matches_rejected() -> None:
    with pytest.raises(ValueError):
        compute_elo_leaderboard([])
    with pytest.raises(ValueError):
        compute_elo_leaderboard([PairwiseMatch("a", "b", "invalid")])
