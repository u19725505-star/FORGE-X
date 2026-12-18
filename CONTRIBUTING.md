# Contributing to FORGE-X

## Before changing code

1. Read the root README and [project status](docs/STATUS.md).
2. Check open [issues](https://github.com/u19725505-star/FORGE-X/issues) and [pull requests](https://github.com/u19725505-star/FORGE-X/pulls).
3. Create a focused branch from the intended base.
4. Keep changes scoped; do not mix task execution changes with unrelated cleanup.

## Local validation

```bash
python -m pip install -e ".[dev]"
./scripts/validate.sh
```

Add or update tests for behavior changes. Do not claim checks passed unless you ran them and can report the actual output.

## PLE-specific requirements

- Follow the current competition guide and official PLE kit.
- Preserve task, trial, model, harness commit, and artifact provenance.
- Do not manually fabricate or modify official run artifacts.
- Do not commit gated dataset contents, tokens, or API keys.
- Keep development-only model experiments separate from submission artifacts.
- Run one task at a time until the first task's deliverable and verifier result have been reviewed.

## Pull requests

A pull request should explain the problem, approach, scope, tests, and any impact on artifact provenance or competition compliance. Keep PRs draft until their stated validation gates are complete.
