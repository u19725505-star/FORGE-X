# FORGE-X v2 — clean PLE harness

Built on the official PLE minimal Python starter. The upstream WebSocket bridge is retained unchanged; the official model loop gains one deterministic calculation tool.

- `serve.py`: upstream model loop plus `forge_x_calculate`.
- `taskbridge.py`: official PLE protocol implementation, unchanged.
- `forge_x/engineering.py`: allow-listed SI calculations across four disciplines.
- `tests/`: deterministic unit tests, not benchmark results.

The calculator does not authenticate evidence, infer design criteria, select governing codes, establish code compliance, or provide engineering sign-off. Arithmetic identity checks are not independent engineering verification.

Run `python -m unittest discover -s tests -v`. Generate `artifacts/` only using the official PLE evaluation runner after gated dataset access is accepted. No benchmark score is claimed until real runs occur.

Upstream: google-research/ple commit 5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2, sample_submissions/minimal.
