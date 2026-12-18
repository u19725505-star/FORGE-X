# FORGE-X

**A reproducible engineering-agent harness for the Physical Engineering's Last Exam (PLE).**

FORGE-X is being developed as a traceable, evidence-driven execution system for long-horizon engineering tasks. It separates task execution, source evidence, calculations, generated deliverables, validation, and benchmark reporting.

> **Status:** Foundation and official-kit integration are under review. No Task 1 deliverable or score is currently claimed. A successful CI/preflight run is not a benchmark result.

## Repository navigation

| Area | What you'll find |
|---|---|
| [Source code](https://github.com/u19725505-star/FORGE-X/tree/main/src) | Core execution and evidence utilities |
| [Configuration](https://github.com/u19725505-star/FORGE-X/tree/main/config) | Explicit project configuration; no committed credentials |
| [Tests](https://github.com/u19725505-star/FORGE-X/tree/main/tests) | Automated checks |
| [Scripts](https://github.com/u19725505-star/FORGE-X/tree/main/scripts) | Local validation helpers |
| [Artifacts](https://github.com/u19725505-star/FORGE-X/tree/main/artifacts) | Officially generated outputs only |
| [Documentation](https://github.com/u19725505-star/FORGE-X/tree/main/docs) | Architecture, workflow, and status |
| [Issues](https://github.com/u19725505-star/FORGE-X/issues) | Bugs, blockers, and planned work |
| [Pull requests](https://github.com/u19725505-star/FORGE-X/pulls) | Proposed changes and reviews |
| [Actions](https://github.com/u19725505-star/FORGE-X/actions) | CI, preflight, and development-run logs |
| [Projects](https://github.com/u19725505-star/FORGE-X/projects) | Work planning board |
| [Wiki](https://github.com/u19725505-star/FORGE-X/wiki) | Extended notes (when published) |
| [Security](https://github.com/u19725505-star/FORGE-X/security) | Security advisories and repository security features |
| [Agents](https://github.com/u19725505-star/FORGE-X/agents) | GitHub agent activity |

## Current project status

- **Competition target:** PLE public development set (29 tasks).
- **Pilot task:** `data-hall-device-takeoff`.
- **Submission branch:** `ple/official-harness-integration` (PR #1 is draft).
- **Development experiment:** `ple/task1-local-dev` (separate branch; local-model experiment only).
- **Default branch:** `main`; it remains the stable foundation.
- **Artifacts and score:** no verified Task 1 artifact or score has been produced yet.
- **Budget:** $0; do not enable paid APIs, hosted inference, or cloud proxies.
- **Credentials:** never commit tokens, API keys, passwords, or private dataset files.

See [project status and decision log](docs/STATUS.md) and [architecture](docs/ARCHITECTURE.md).

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
./scripts/validate.sh
```

## PLE workflow

1. Read the current [PLE competition guide](https://ple-bench.com/competition/guide) and [official PLE repository](https://github.com/google-research/ple).
2. Use the pinned official kit and validate the harness before any evaluation.
3. Run one task at a time, starting with `data-hall-device-takeoff`.
4. Preserve the model identity, harness commit, task/trial identifiers, execution logs, verifier output, and artifact hashes.
5. Run official artifact validation and offline grading before treating an artifact as submission-ready.
6. Write competition claims only from reproducible results.

**Model policy:** Local open-weight or participant-key experiments may be useful for development, but they are not automatically valid competition artifacts. Follow the live competition rules and the official kit's model/artifact rules. Do not relabel local-model output as sponsored-model output.

## Evidence and reporting rules

- A passing unit test, build, or preflight is not a task completion.
- A task completion requires the actual requested deliverable and recorded verifier result.
- Never invent reward scores, success rates, ablations, cost figures, or model comparisons.
- Keep raw source files, derived calculations, assumptions, review decisions, and final deliverables distinguishable.
- Do not commit secrets or gated dataset contents.
- Keep experimental runs isolated from the stable default branch.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development process and [SECURITY.md](SECURITY.md) for vulnerability reporting guidance. Use the issue and pull-request templates when proposing changes.
