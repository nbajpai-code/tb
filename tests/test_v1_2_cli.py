from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_v1_2_cli_export_formats_and_score_subcommand():
    stats_proc = subprocess.run(
        [sys.executable, "tb_cli.py", "stats"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    stats = json.loads(stats_proc.stdout)
    assert stats["total_tasks"] == 22
    assert stats["total_categories"] == 8
    assert stats["total_test_cases"] == 38

    oai_proc = subprocess.run(
        [sys.executable, "tb_cli.py", "export", "--format", "openai-evals", "--category", "8"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert len([line for line in oai_proc.stdout.splitlines() if line.strip()]) == 3

    lf_proc = subprocess.run(
        [sys.executable, "tb_cli.py", "export", "--format", "langfuse", "--category", "8"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert len(json.loads(lf_proc.stdout)["items"]) == 3

    for fmt, needle in [("json", '"pass_rate": 1.0'), ("markdown", "Terminal Benchmark Scorecard"), ("junit", "<testsuite")]:
        proc = subprocess.run(
            [sys.executable, "tb_cli.py", "score", "--dry-run", "--format", fmt],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        assert needle in proc.stdout
