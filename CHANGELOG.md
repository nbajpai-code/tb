# Changelog

All notable changes to **tb (LLM Benchmarking Tasks)** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-24

### Added
- **Category 7 — Agentic Security & Tool-Use Tasks:** Added 3 structured tasks (`7.1` OWASP ASI01 Prompt-Injection Resistance, `7.2` Policy-Gated Tool Invocation, `7.3` Structured SIEM Triage Normalization) bringing the suite to 19 tasks / 7 categories.
- **Stats & Multi-Framework Exporters:** Added `tb-cli stats`, `--format deepeval` (`tb_exporters.py`), and `--format inspect` (`tb_inspect.py`) alongside `jsonl` and `promptfoo`.

## [1.0.0] - 2026-12-24

### Added
- **Packaging & Release Engineering:** Added `pyproject.toml`, `tb-cli --version` entrypoint, `CHANGELOG.md`, and tag-triggered `.github/workflows/release.yml` (wheel/sdist build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publication).
- **Benchmark CLI (`tb_cli.py`):** Structured markdown parser, schema validator (`validate`), category filter (`list`), and `jsonl` / `promptfoo` exporters across 16 tasks / 29 test cases in 6 categories.
- **CI & Automated Stats:** Pytest test suite and scheduled README metrics updater.
