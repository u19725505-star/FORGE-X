# FORGE-X

A model-agnostic engineering-task execution foundation for the Physical Engineering Last Exam (PLE).

## Current status

- Model selection: intentionally unset.
- API credentials: none required or configured.
- Paid services: none.
- Notebooks: none.
- Task 1: framework and artifact contract only; no official evaluation has been run.

This repository establishes deterministic configuration validation, evidence records, task execution boundaries, and reproducible artifact packaging. It does not claim benchmark performance.

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
./scripts/validate.sh
```

## Configuration

`config/models.yaml` deliberately contains an empty model registry. No default model, provider, endpoint, or credential is assumed. A model adapter must be explicitly designed and selected before inference can run.

## Task 1 evaluation boundary

The Task 1 runner currently supports deterministic input validation and evidence/artifact preparation. It refuses to run inference/evaluation when no model adapter is configured. Official PLE evaluation must be performed by the official evaluator; local tests and preflight checks are not official scores.

Artifacts are written beneath `artifacts/` and include a manifest with file hashes. Generated artifacts are evidence only when traceable to source inputs and recorded operations.
