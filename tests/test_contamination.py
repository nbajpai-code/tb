"""Unit tests for tb_contamination."""

import pytest

from tb_contamination import detect_contamination


def test_detect_contamination_flags_leaked_prompt() -> None:
    tasks = {
        "t1": "Write a bash script that parses nginx access logs and prints top 5 IP addresses",
        "t2": "Configure an eBPF XDP filter dropping malformed UDP packets on port 9999",
    }
    corpus = {
        "blog-1": "Tutorial: Write a bash script that parses nginx access logs and prints top 5 IP addresses quickly."
    }
    report = detect_contamination(tasks, corpus, ngram_size=5)
    assert report.total_tasks == 2
    assert report.high_risk_count == 1
    assert report.clean_count == 1
    assert report.tasks[0].risk_level == "HIGH"
    assert report.tasks[0].matched_source == "blog-1"
    assert len(report.digest_sha256) == 64


def test_invalid_contamination_params() -> None:
    with pytest.raises(ValueError):
        detect_contamination({}, {}, ngram_size=1)
    with pytest.raises(ValueError):
        detect_contamination({}, {}, high_threshold=0.2, medium_threshold=0.5)
