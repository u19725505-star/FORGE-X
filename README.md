# FORGE-X

A Pi-based engineering-task execution harness and reproducible evidence foundation for the Physical Engineering's Last Exam (PLE).

## Current status

- Stage 2 target model: `google-cloud/claude-opus-5-5` in `submission.yaml` (one of the competition-supported identifiers).
- Credentials: no API keys or service credentials are committed.
- Cost: no paid model proxy or cloud service is configured or started.
- Dataset access: the gated PLE dataset is accessible through the repository's Hugging Face Actions secret.
- Harness: official PLE-kit validation and Docker bundle build passed in GitHub Actions.
- Development artifacts: **not yet generated**. `artifacts/` currently contains only a placeholder; no dev score or engineering deliverable is claimed.
- Notebooks: Kaggle notebooks are not required for submission. They may be used as an optional local-model host if a suitable free GPU runtime is available.

## Competition submission requirements

The official entry is a Kaggle Writeup (maximum 2,000 words), not a direct submission on ple-bench.com. It must cover all five Stage 1 rubric criteria and include a Media Gallery cover image plus three evidence-based figures: architecture, score versus cost, and failure breakdown across the 29 public dev tasks.

The Writeup's Project Links must point to this GitHub repository, and its top must identify the exact 40-character commit SHA. That same commit must contain `submission.yaml`, `serve.py`, `harness.py`, an Apache-2.0 or MIT license, and the unpacked `artifacts/` directory. It must pass the official kit's `check` and `artifacts` commands.

## Model and artifact policy

The competition accepts only the eleven official `google-cloud/*` model identifiers for Stage 2. Local development is different: the official rules permit generating dev artifacts with a self-hosted open-weight model or a personal API/subscription model, then switching `model_api` back to the chosen official `google-cloud/*` identifier before the submission commit. The Writeup must disclose the local harness model and judge setup used to generate dev scores. Organizers re-score committed artifacts with their official judge.

Do not start a paid Vertex AI proxy. Keep all credentials outside the repository (for example, in an ignored local env file or GitHub Actions secrets). Do not commit artifacts until they have actually been exported by the official `eval/run.py` workflow and reviewed. Do not invent scores, ablations, model comparisons, or failure categories.

## Harness architecture

The competition harness in `harness.py` uses Pi and the PLE task relay. Pi runs in the serve container; task file operations and MCP tools are relayed into the isolated task container. The evaluator supplies the model environment during Stage 2. The separate `config/models.yaml` belongs to the deterministic evidence/configuration utilities and intentionally has no local model credentials.

## Task 1 execution boundary

The first controlled trial target is `data-hall-device-takeoff`. Work is intentionally serialized: one task and one trial at a time before scaling to the full 29-task development set.

The gated Task 1 metadata currently specifies:
- Agent timeout: 21,600 seconds (6 hours).
- Task environment: 4 CPUs and 8,192 MiB RAM.
- Verifier timeout: 4,800 seconds (80 minutes), with 4 CPUs and 8,192 MiB RAM.
- Required deliverable: `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`.

The GitHub Actions preflight downloads only `task.toml`, checks the required task profile and deliverable path, measures runner resources, and checks Docker. It does not start the task or call a model. The latest preflight passed. A task run still requires a reachable model endpoint and enough Docker capacity.

## Development evaluation sequence

1. Select a no-cost local/self-hosted model that supports reliable tool calls and can be reached by the Dockerized serve and verifier containers.
2. Run only Task 1 as a controlled pilot; inspect the real deliverable and verifier output before proceeding.
3. Run the remaining public dev tasks, keeping results, runtime, token usage, and costs traceable.
4. Run at least one second model across the 29 dev tasks for the cross-model rubric criterion, if compute access permits.
5. Export artifacts with the official `uv run python eval/run.py` workflow. Run `uv run python -m kit artifacts`, `uv run python -m kit check`, and the offline artifact grading command.
6. Prepare the Kaggle Writeup from measured results only. Include controlled ablations and failed approaches only when they were actually tested.

The full dev-set run is resource intensive: the official kit estimates up to 6 CPUs and 16.25 GB RAM per concurrent slot for the full set, plus large world images and potentially long task runtimes. Start with one task, not 29 parallel jobs.

## Quick start: foundation utilities

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
./scripts/validate.sh
```

## Evidence discipline

Artifacts belong beneath `artifacts/` and must be traceable to source inputs and recorded operations. Keep source drawings, calculations, assumptions, review dispositions, and generated deliverables distinguishable. Never mark an item verified without a reproducible check.
