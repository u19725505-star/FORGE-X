# FORGE-X notebook-to-submission research map

This file records which notebook experiments informed the submission code. It is an implementation map, not a claim that synthetic fixtures are benchmark results.

## Source of truth

The research notebook used for this rebuild is the 65-cell FORGE-X setup notebook supplied by the project owner. Its official PLE reference was pinned to `8320f0402fdca9f42476607f72bcfd5271cd50c9`. The official reference tree is treated as read-only.

## Experiments carried forward

| Notebook stage | Experiment | Repository implementation |
|---|---|---|
| Cell 7 | SI dimensional algebra, unit-aware quantities, dimensional compatibility, dependency invalidation, constraint checks | `submission/forge_x_engine.py`: `Quantity`, unit registry, dimensional input validation |
| Cell 8 | Evidence Fabric, provenance records, conflict/invalidation concepts, knowledge graph | `submission/forge_x_engine.py`: task-scoped file observations and excerpt-bound evidence records |
| Cell 16 | Structural, civil, electrical and mechanical solver methods; calculation and verification registers | `submission/forge_x_engine.py` and `submission/forge_x_runtime.py`: 12 bounded solver methods, normalized SI values and numerical cross-checks |
| Cell 18 | Research reporting and separation of synthetic results from benchmark results | This map and the submission README preserve the distinction |
| Cell 24 | Task interpretation, orchestration, evidence acquisition, solver routing, verification and recovery | Task-scoped lifecycle/events plus model instructions in `forge_x_engine.py`; the model remains responsible for task-specific engineering judgment |
| Cells 26–27 | Official loop integration, local tool dispatch, preservation of official tool fallback | `submission/serve.py`: local FORGE-X tools alongside official PLE tools |
| Cells 28–33 | Launch blockers, official contract recovery, candidate reconciliation, CI bundle | Pinned official taskbridge/harness contract, CI and explicit runtime prerequisites |

## What the engine does

- Represents supported physical units with SI conversion factors and five-base-dimension vectors.
- Rejects incompatible dimensions and invalid physical denominators for the supported methods.
- Supports 12 deterministic methods across four disciplines.
- Records task-scoped calculations, tool observations, evidence references and event hashes.
- Allows evidence registration only when the referenced path was previously read through the official `read_file` tool and the supplied excerpt matches the observed text.
- Keeps source authentication false and engineering signoff unresolved; hashes establish integrity of captured bytes, not source authenticity or correctness.
- Exposes the official task MCP servers through `taskbridge.MCPClient`, with direct schemas for small catalogs and search/call tools for larger catalogs.

## Important limitations

The notebook's Cell 16 calculation/evidence records were explicitly classified as synthetic fixtures. Their successful local checks are architecture tests, not proof of PLE task performance. The new runtime calculations are deterministic utilities; they do not replace task-specific code interpretation, design criteria, engineering review, or professional signoff.

The current CI workflow validates Python, deterministic tools, an offline mocked model loop, and the official PLE kit's submission validation/build. It does not invoke the official 29-task evaluation runner, generate official `artifacts/`, authenticate a Google Cloud model proxy, or measure a leaderboard score.

## Reproduction

Run the unit tests with:

```bash
PYTHONPATH=submission FORGE_X_STATE_DIR=/tmp/forge-x-tests \
  python -m unittest discover -s submission/tests -v
```

The GitHub Actions workflow runs this suite and validates/builds against the pinned official PLE repository. Before an actual entry is ready, run the official `kit check`, generate all required public dev-set artifacts with the exact configured model, validate the artifacts, and submit the resulting commit through the competition's announced Kaggle workflow.
