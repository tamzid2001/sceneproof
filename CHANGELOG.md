# Changelog

## 0.1.0 — 2026-10-27
- Initial hackathon release: deterministic scene verifier, counterfactual engine, human approval gate,
  hash-chained ledger, Muse Spark / SAM 3.1 / Muse Image adapters, bento web UI, CLI, 16 tests.

## 2026-12-20

Added offline inspection and comparison of supplied scenes, continuous stage analysis, bearing and shelf reasoning, spatial queries, measurement uncertainty, edit evidence and verdict attribution. See the [complete change index](docs/analysis/REQUIREMENTS.md).

Corrected input-order dependence of tall-stack warnings and decision reuse across different proposals. Invalid edits now return an input error. The counterfactual CLI uses the resulting verdict for its exit code. Existing approved actions with different parameters require a fresh decision.
