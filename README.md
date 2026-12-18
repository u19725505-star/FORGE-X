# FORGE-X

A Pi-based engineering-task execution harness and reproducible evidence foundation for the Physical Engineering's Last Exam (PLE).

## Current status

- Competition submission model: `google-cloud/claude-opus-5-5`, declared in `submission.yaml`.
- Credentials: no API keys or service credentials are committed.
- Cost: no paid model proxy or cloud service is configured or started.
- Dataset access: the gated PLE dataset is accessible through the repository's Hugging Face Actions secret.
- Task 1: dataset metadata and runner-capacity preflight passed. The engineering task itself has **not** been executed or graded.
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

The harness expects the evaluator-provided model environment and the task relay. Repository CI validates the Python/Node dependencies and invokes the official PLE kit's submission validation and Docker bundle build. These checks do not call a model or run an engineering task.

## Task 1 execution boundary

The first target is `data-hall-device-takeoff`. Work is intentionally serialized: one task and one trial at a time.

The gated Task 1 metadata currently specifies:
- Agent timeout: 21,600 seconds (6 hours).
- Task environment: 4 CPUs and 8,192 MiB RAM.
- Verifier timeout: 4,800 seconds (80 minutes), with 4 CPUs and 8,192 MiB RAM.
- Required deliverable: `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`.

The GitHub Actions preflight downloads only `task.toml`, checks that the required task profile and deliverable path have not changed, checks available runner resources and Docker, and does not start the task or call a model. The current hosted runner has sufficient RAM and disk for the declared task plus the harness sidecars; its CPU quotas are shared, so execution may be slower than a dedicated machine.

A task run still requires a model endpoint. The official Google-sponsored model route is retained for competition compliance. Do not replace it in the submitted configuration with an unapproved model or commit artifacts produced by a different model. No benchmark score or completed takeoff is claimed until a real run and verifier result exist.

## Evidence and artifacts

Artifacts belong beneath `artifacts/` and must be traceable to source inputs and recorded operations. Keep source drawings, calculations, assumptions, review dispositions, and generated deliverables distinguishable. Never mark an item verified without a reproducible check.
