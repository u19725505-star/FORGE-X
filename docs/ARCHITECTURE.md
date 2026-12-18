# Architecture

## Design goals

- Reproducible execution of engineering tasks.
- Clear separation between source evidence, assumptions, calculations, generated files, and verification.
- Deterministic configuration and artifact bookkeeping.
- Explicit model provenance and zero secret leakage.
- One-task-at-a-time development until the process is validated.

## Main areas

- `src/`: core utilities and execution/evidence logic.
- `config/`: non-secret configuration.
- `tests/`: automated project checks.
- `scripts/`: repeatable local validation.
- `artifacts/`: official-run outputs only; never hand-edit benchmark outputs.
- `.github/workflows/`: CI and explicitly scoped PLE preflight/development workflows.

The PLE submission harness and the foundation utilities have distinct responsibilities. Do not assume that a helper configuration file is the official evaluator's model configuration.

## Evidence lifecycle

1. Identify the task inputs and preserve their provenance.
2. Record assumptions and any unresolved ambiguity.
3. Perform calculations and tool operations with traceable inputs.
4. Generate the requested engineering deliverable.
5. Validate the deliverable independently.
6. Record verifier output, execution metadata, and cryptographic hashes.
7. Export artifacts using the official PLE kit.

## Trust boundaries

- Dataset credentials are provided through GitHub Actions secrets, never repository files.
- Task containers are treated as isolated execution environments.
- Model endpoints and model identity must be explicit.
- Local-model development runs are not represented as official sponsored-model runs.
- No generated artifact is considered verified without the official or independently documented checks.
