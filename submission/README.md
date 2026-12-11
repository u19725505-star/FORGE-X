# FORGE-X submission

**Federated Orchestration and Reasoning for Grounded Engineering**

This harness is based on the official PLE Python taskbridge and the notebook research map in `../research/NOTEBOOK_RESEARCH_MAP.md`. It uses the Google-sponsored `google-cloud/gemini-3.8-flash` model declaration; no personal model API key is committed.

## Runtime

- `serve.py`: official PLE WebSocket loop, FORGE-X tool mediation, task MCP discovery/routing and deadline handling.
- `taskbridge.py`: pinned official PLE taskbridge implementation.
- `forge_x_runtime.py`: OpenAI-compatible local function-tool schemas and dispatch.
- `forge_x_engine.py`: dimensional unit checks, four-discipline solver methods, task-scoped evidence traceability and audit events.
- `forge_x_agent.py`: compatibility facade for the prior notebook-derived agent ledger.
- `tests/test_engine.py`: deterministic dimensional, solver, evidence and task-isolation tests.
- `tests/test_mcp.py`: offline tests for direct MCP tools and large-catalog search/call routing.
- `submission.yaml`: model, install and serve configuration.

## Engineering methods

The local calculation tool supports:

| Discipline | Methods |
|---|---|
| Structural | Axial stress, axial strain, Hooke's-law stress |
| Civil | Rectangular area, prismatic volume, discharge |
| Electrical | Ohm's-law current, electrical power, series resistance |
| Mechanical | Newton's second law, kinetic energy, mechanical work |

Prefer unit-bearing inputs such as `{"value": 100, "unit": "kN"}`. Bare numeric inputs are interpreted in SI base units and explicitly flagged as assumptions. Supported units are defined in `forge_x_engine.py`; unsupported units and dimension mismatches are rejected.

The numerical cross-check uses a second expression path over the same supplied inputs. It is **not** an independent engineering review. Every local calculation keeps `engineering_status=UNRESOLVED`, `engineering_signoff=false`, and `evidence_authenticated=false`.

## Evidence and MCP

The evidence tool accepts an exact excerpt only from a path previously read through the official `read_file` tool during the same task. It records the observed file-text hash, excerpt hash, source path and evidence class. This supports traceability but does not prove that a source is authentic, current, complete or correct.

Task-provided MCP servers are initialized using `taskbridge.MCPClient`. Small tool catalogs are exposed directly as function tools. Large catalogs are exposed through `mcp_find` and `mcp_call`. Original PLE shell/file tools remain available.

## Local tests

```bash
PYTHONPATH=. FORGE_X_STATE_DIR=/tmp/forge-x-tests \
  python -m unittest discover -s tests -v
```

## Official PLE readiness

A GitHub Actions pass establishes syntax, deterministic tests, offline loop behavior, and official kit validation/build only. It does not establish live model execution, public task success, hidden-task performance, or leaderboard score.

Before a competition entry is ready:

1. Run the official `python -m kit check` with the required Docker runtime, Harbor/task environment, and Google model proxy.
2. Run the official `eval/run.py` on all 29 public dev tasks using this exact `model_api`.
3. Preserve evaluator-produced files under `artifacts/` and run `python -m kit artifacts`.
4. Confirm `python -m kit check` reports `ready to submit`.
5. Commit the harness and validated artifacts, then follow the Kaggle competition's submission instructions.

The Google-sponsored hosted model is not a personal API key, but local use of the official Google Cloud model proxy may require a Google Cloud project and can incur charges. Do not run it unless the cost is understood and authorized. The notebook experiments and this repository do not claim that any public dev task has been completed.
