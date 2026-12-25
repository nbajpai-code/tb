# Changelog

All notable changes to **tb (LLM Benchmarking Tasks)** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.0] - 2026-12-25

### Added
- **Benchmark N-Gram Contamination & Prompt Leakage Detector (`tb_contamination.py`, #20, #23):** Measures n-gram containment overlap against reference corpora with `HIGH`/`MEDIUM`/`CLEAN` risk tiers and SHA-256 digest.
- **Execution Latency, Token Efficiency & Cost-Per-Pass Profiler (`tb_profiler.py`, #21, #24):** Computes P50/P95/P99 latency, tokens-per-passed-task, and USD cost-per-solved-task across benchmark runs.

## [1.3.0] - 2026-12-25

### Added
- **Elo Pairwise Model Leaderboard Engine (`tb_leaderboard.py`, #17):** Computes Elo ratings, win/loss/tie records, win-rate percentages, and canonical SHA-256 attestations from head-to-head benchmark matches.
- **Unbiased Pass@k Estimator & Cost-Accuracy Pareto Frontier (`tb_pareto.py`, #18):** Exact unbiased `pass@k` estimator plus Pareto-optimal model identification vs. dominated alternatives.

## [1.2.0] - 2026-12-25

### Added
- **Category 8 — RAG Groundedness & Eval Engineering Tasks (#13):** Added 3 structured tasks (`8.1` Zero-Hallucination Citation Grounding, `8.2` Multi-Hop Context Reconciliation & Contradiction Detection, `8.3` LLM-as-a-Judge Calibration & Position-Bias Audit) bringing the suite to 22 tasks / 8 categories / 38 test cases.
- **Deterministic Offline Task Runner & Rubric Scorer (`tb_runner.py`, `tb-cli score`, #14):** Scores JSONL model predictions (or `--dry-run` smoke predictions) with JSON validation, objective keyword coverage, per-category pass rates, p95 latency, SHA-256 run digests, and Markdown scorecards.
- **OpenAI Evals, Langfuse, & JUnit XML Exporters + Security CI (`tb_formats.py`, `.github/workflows/security.yml`, #15):** Added `--format openai-evals`, `--format langfuse`, `score --format junit`, and automated Ruff/Bandit security checks.

## [1.1.0] - 2026-12-24

### Added
- **Category 7 — Agentic Security & Tool-Use Tasks:** Added 3 structured tasks (`7.1` OWASP ASI01 Prompt-Injection Resistance, `7.2` Policy-Gated Tool Invocation, `7.3` Structured SIEM Triage Normalization) bringing the suite to 19 tasks / 7 categories.
- **Stats & Multi-Framework Exporters:** Added `tb-cli stats`, `--format deepeval` (`tb_exporters.py`), and `--format inspect` (`tb_inspect.py`) alongside `jsonl` and `promptfoo`.

## [1.0.0] - 2026-12-24

### Added
- **Packaging & Release Engineering:** Added `pyproject.toml`, `tb-cli --version` entrypoint, `CHANGELOG.md`, and tag-triggered `.github/workflows/release.yml` (wheel/sdist build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publication).
- **Benchmark CLI (`tb_cli.py`):** Structured markdown parser, schema validator (`validate`), category filter (`list`), and `jsonl` / `promptfoo` exporters across 16 tasks / 29 test cases in 6 categories.
- **CI & Automated Stats:** Pytest test suite and scheduled README metrics updater.
