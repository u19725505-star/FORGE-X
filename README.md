# FORGE-X

A Pi-based engineering-task execution harness and reproducible evidence foundation for the Physical Engineering's Last Exam (PLE).

## Current status

- Competition submission model: `google-cloud/claude-opus-5-5`, declared in `submission.yaml`.
- Credentials: no API keys or service credentials are committed.
- Cost: no paid model proxy or cloud service is configured or started.
- Dataset access: the gated PLE dataset is accessible through the repository's Hugging Face Actions secret.
- Task 1: preflight has run; the engineering task itself has **not** yet been executed or officially evaluated.
- Notebooks: none required or included.

The competition harness in `harness.py` uses Pi and the PLE task relay. The separate `config/models.yaml` belongs to the deterministic evidence/configuration utilities and intentionally has no local model credentials. These are distinct configuration layers.

## Quick start: foundation utilities

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
./scripts/validate.sh
```

## Competition harness

The official PLE evaluator supplies the model environment for competition evaluation. `submission.yaml` declares the allowed Google Cloud model route; it does not contain credentials. A local Google-sponsored model proxy backed by a personal Vertex AI project can incur charges, so this repository does not start or configure that proxy.

The harness expects the evaluator-provided model environment and the task relay. A successful repository CI or dataset preflight is not an agent run, a task completion, or an official score.

## Task 1 evaluation boundary

The first target is `data-hall-device-takeoff`. Work is intentionally serialized: one task and one trial at a time. The Task 1 resource preflight confirms dataset metadata access and reports runner capacity; it does not launch the task or call a model. Do not treat placeholder files, design notes, or local tests as verified takeoff deliverables.

Official evaluation must be performed by the official PLE evaluator. No benchmark performance is claimed until the evaluator produces results.

## Evidence and artifacts

Artifacts belong beneath `artifacts/` and must be traceable to source inputs and recorded operations. Keep source drawings, calculations, assumptions, review dispositions, and generated deliverables distinguishable. Never mark an item verified without a reproducible check.
