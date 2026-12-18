# FORGE-X

A Pi-based engineering-task execution harness and reproducible evidence foundation for the Physical Engineering's Last Exam (PLE).

## Current status

- Submission target: the Google-sponsored PLE competition models; current supported identifiers are listed in the live competition guide and official kit.
- Credentials: no API keys or service credentials are committed.
- Cost: no paid model proxy or cloud service is configured or started.
- Dataset access: the gated PLE dataset is accessible through the repository's Hugging Face Actions secret.
- Harness: official PLE-kit validation and Docker bundle build passed in GitHub Actions.
- Development artifacts: **not yet generated**. `artifacts/` currently contains only a placeholder; no dev score or engineering deliverable is claimed.
- Notebooks: Kaggle notebooks are not required by the PLE harness workflow.

## Competition submission requirements

The competition entry is a GitHub harness and its public-dev-set artifacts, submitted through the Kaggle competition. Follow the live [PLE competition guide](https://ple-bench.com/competition/guide), Kaggle rules, and the pinned official kit documentation for the final writeup and submission format. Do not assume that a local benchmark run or a passing Docker build is a submitted entry.

The repository entry needs `submission.yaml`, `serve.py`, `harness.py`, the required license, and the artifacts exported by the official `eval/run.py` workflow. Run the current official `kit check`, `kit artifacts`, and offline artifact-grading commands before submission. Any Kaggle Writeup requirements (word limit, project link, commit SHA, gallery images, or figures) must be taken from the live competition page and its current rules.

## Model and artifact policy

**Important: follow the current live rules, not the earlier local-model workaround described in prior planning notes.** The current [PLE competition guide](https://ple-bench.com/competition/guide) says competition entries use Google-sponsored models and that personal API keys and independently hosted model servers are not accepted. The official [local-model documentation](https://github.com/google-research/ple/blob/main/docs/local-models.md) describes self-hosted or personal-key models as local experiments only; those entries are not submission-ready. The official [rules](https://github.com/google-research/ple/blob/main/docs/rules.md) require committed artifacts to be exported by `eval/run.py` using the same `model_api` the harness actually calls.

The documented local proxy for `google-cloud/*` models uses the participant's Google Cloud project and can incur charges. **Do not start it** under the $0 budget constraint. Do not use a Kaggle-hosted open-weight model or personal API key to create purported submission artifacts unless the organizers explicitly confirm in writing that this is permitted under the current competition rules.

Current blocker: we have not established a no-cost, authorized way to call the sponsored model during local development. No participant-accessible, authorized no-cost development endpoint has been established in this repository. Do not assume the official evaluator's injected credentials are available to GitHub Actions, do not request or use a paid proxy under the $0 budget constraint, and do not launch the dev task or claim an artifact score until an authorized no-cost route is actually available.

Keep all credentials outside the repository. Do not commit artifacts until they have actually been exported by the official workflow and reviewed. Do not invent scores, ablations, model comparisons, or failure categories.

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

1. Do not launch `eval/run.py` locally until an authorized Google-sponsored model endpoint and credentials are available. The evaluator-injected key is for official evaluation; local development of `google-cloud/*` models requires the documented Vertex AI proxy (which can incur charges) or an organizer-provided development endpoint.
2. Once authorized no-cost access is confirmed, run only Task 1 (`data-hall-device-takeoff`) as a controlled pilot; inspect the actual deliverable ZIP and verifier output before proceeding.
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
