# SceneProof

**Segment it. Intervene. Prove it.**

**Live demo: https://sceneproof-ten.vercel.app** · Repo: https://github.com/tamzid2001/sceneproof

Counterfactual world-model verifier for robotics & embodied AI — built for the
**Meta Global AI Developer Hackathon 2026** (Oct 26 – Nov 4, 2026), Theme 2:
*Push the Frontier*, Indie track.

> World models and robot planners produce scenes that *look* right. SceneProof
> asks the harder question: **does this world actually hold together — and what
> breaks if we change one thing?** Every answer is a deterministic, replayable
> proof, not a model's opinion.

## The idea in 30 seconds

1. **Load a scene** — objects with geometry on a stage (or, with a key, segment a
   real image with **SAM 3.1**).
2. **Intervene** — move, remove, resize, add. *"What if the shelf disappears?"*
3. **Human approval gate** — sensitive interventions (removing a support, touching
   a human/vehicle) cannot run until a named human approves. The decision is
   written to a hash-chained audit ledger.
4. **Prove it** — a deterministic constraint engine (bounds, interpenetration,
   support/gravity, stack stability) re-verifies the counterfactual world and
   returns a signed-off verdict: feasible or not, score, violations, effect size.
5. **Explain it** — **Muse Spark 1.3** narrates the verdict. It may explain the
   proof; it may never change it. **Muse Image** can render the counterfactual.

That separation — *models propose and explain, deterministic code decides* — is
the product.

## Run it (no keys, no install friction)

```bash
python3 -m pytest -q                      # offline test suite
PYTHONPATH=src python3 -m sceneproof demo # CLI proof in your terminal
PYTHONPATH=src python3 -m sceneproof.web --port 8000   # → http://127.0.0.1:8000
# or: pip install . && sceneproof demo
```

No `MODEL_API_KEY`? The demo still runs end-to-end and says so honestly:
explanations are labelled `OFFLINE_REFERENCE`, Meta calls report
`BLOCKED_CREDENTIALS`. Nothing is faked. With a key, set `MODEL_API_KEY`
(see `.env.example`) and the same verdicts get Muse Spark narration,
SAM 3.1 segmentation, and Muse Image counterfactual renders.

## How Meta models are used

| Model | Role in SceneProof | Endpoint |
|---|---|---|
| Muse Spark 1.3 (`muse-spark-1.3`) | Narrates deterministic verdicts for engineers | `POST /v1/responses` |
| SAM 3.1 (`sam-3.1`) | Segments a scene image into candidate objects | `POST /v1/responses` |
| Muse Image (`muse-image-1.0`) | Renders the counterfactual scene for visual diff | `POST /v1/images/generations` |

Base URL `https://api.meta.ai/v1`, Bearer `MODEL_API_KEY` — per
[Meta Model API docs](https://dev.meta.ai/docs). Adapters live in
`src/sceneproof/providers.py`; the verdict path never depends on them.

## Architecture

```
web UI (bento stage) ─┐
CLI ──────────────────┼─► Engine ─► Constraint verifier (source of truth)
                      │      ├────► Approval gate ─► hash-chained Ledger
                      │      └────► Meta adapters (explain / segment / render)
```

- `src/sceneproof/constraints.py` — the verifier. Deterministic, seeded, tested.
- `src/sceneproof/scene.py` — scene generator + counterfactual interventions.
- `src/sceneproof/ledger.py` — append-only hash chain; tamper-evident replay.
- `src/sceneproof/engine.py` — verify → approve → intervene → re-verify → explain.
- `src/sceneproof/web.py` + `web/` — zero-dependency UI (stdlib HTTP server).

Design language: Dribbble-style dark bento hierarchy for data density, Mobbin
shipped-app patterns (pre-flight intro, stepper, empty state, progressive
disclosure) for trust. Rationale in [docs/DESIGN.md](docs/DESIGN.md).

## Why this, why now

This repo is a clean-room synthesis of patterns proven across the author's
private research portfolio (agent reliability scorecards, permission firewalls,
human-approval ledgers, patch/world-model verifiers) — re-built from scratch as
one focused, public, demo-able product. The deep review that produced it is in
[docs/CODE_REVIEW.md](docs/CODE_REVIEW.md). What it deliberately does **not**
claim is in [LIMITATIONS.md](LIMITATIONS.md).

## Submission

Hackathon submission text, demo-video script and judging-criteria mapping:
[SUBMISSION.md](SUBMISSION.md) · [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md).
Submissions close **Nov 4, 2026, 9:00 PM ET**.

MIT — original work only. No private or third-party code copied.

### Verify your own scene

Upload a scene JSON file in the browser, or send a document with `id` and
`objects` to `POST /api/scene`. Each object needs a unique `id`, supported
`kind` and normalized rectangle `x`, `y`, `w`, `h`. To verify it through
`POST /api/run`, supply the returned scene under `scene` in place of a seed.
Both responses include the scene fingerprint and its provenance.

## Offline spatial review

Run `PYTHONPATH=src python -m sceneproof inspect examples/scene.json` to inspect contact paths, occupied area, empty space, evidence and a text map. Supply `--compare other.json` to attribute changes in the verdict. Neither command contacts a provider. The Python modules also cover arrangement, idealized load examples, spatial descriptions, uncertainty bounds and proposal checks.

[User guide](docs/INSPECTION.md) · [Investigation](docs/analysis/SYSTEM.md) · [Models](docs/analysis/MODELS.md) · [Requirements](docs/analysis/REQUIREMENTS.md)

A counterfactual CLI command now returns status 1 if its resulting scene is infeasible. Previously it used the starting scene. Sensitive approvals cover the exact proposal and object kind from the scene.
