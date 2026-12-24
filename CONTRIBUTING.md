# Contributing to `tb` (LLM Benchmarking Tasks)

Contributions are welcome! You can add new terminal-based LLM evaluation tasks, expand test cases, or add export formats to `tb_cli.py`.

## Workflow

1. Create a feature branch (`git checkout -b feat/add-task-xyz`).
2. Add or update tasks in `LLM_Benchmarking_Tasks.md` following the existing heading structure (`## N - Category`, `### N.M - Task Title`, `**Objective:**`, `**Instructions:**`, `#### Test Case ...`).
3. Validate and test locally:
   ```bash
   python3 tb_cli.py validate
   PYTHONPATH=. pytest -v
   ```
4. Open a Pull Request describing your additions.
