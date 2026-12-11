# FORGE-X v2 — clean PLE harness

A compact, evidence-conscious agent based on the official PLE minimal Python starter.

- Official PLE `taskbridge.py` is vendored unchanged.
- `serve.py` retains the upstream minimal model loop and adds a deterministic `forge_x_calculate` tool.
- `forge_x/engineering.py` contains allow-listed SI calculations across structural, civil, electrical, and mechanical disciplines.
- Results expose formulas, inputs, outputs, arithmetic residuals, assumptions, and an explicit engineering-review requirement.

The calculator does not authenticate evidence, infer design criteria, select governing codes, establish code compliance, or provide engineering sign-off. An arithmetic identity check is not independent engineering verification.

Run `python -m unittest discover -s tests -v`. These tests are not PLE benchmark scores. Generate `artifacts/` only with the official PLE evaluation runner after gated dataset access is accepted. No benchmark score is claimed until real runs occur.

Upstream baseline: google-research/ple commit 5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2, sample_submissions/minimal.
