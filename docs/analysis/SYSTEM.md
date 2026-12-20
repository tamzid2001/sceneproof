# Offline spatial inspection

## Investigation

Main at 093300e7 accepts user geometry. The preceding changes at 6e9577aa, 61192aa7 and 9f4399c3 added real counterfactual geometry and accessible controls. The constraints engine checks rectangular stage bounds, overlap, direct support and tall stacks. An Engine owns an in-memory human decision log, calls the verifier on the supplied scene and optionally delegates explanation. CLI and standard-library HTTP handlers share Python models. The serverless entry reuses the handler. The push and pull request workflow runs pytest, CLI and local smoke on 3.10 and 3.12. There were 19 passing baseline cases locally. Packaging uses setuptools.

A client could supply an inaccurate kind for a move in Python. The original decision key omitted dimensions and offsets. Tall-stack reporting depended on the first supporter in input order. The command-line counterfactual exit code inspected the original verdict. These are corrected with regression coverage. The laboratory does not authenticate operators, provide robot controls, operate a real shelf, certify loads or contact model providers.

## Requirements and design

Scene authors need to review imports before acting. Simulation researchers need to distinguish causal effects from representation artifacts. Reviewers need accessible explanations, not just a score. The original verifier continues to own the verdict. All extra geometry, engineering illustrations and hypothetical bounds are advisory. Use small immutable Python values, keep input in memory and discard working tables after each call.

| Component | Input, method and output | Control |
|---|---|---|
| section | Divide at every rectangle edge and integrate occupancy on cells | Stage clipping, strict identity |
| bearing | Sweep bearing strips and evaluate support from lower to higher elevations | Exclude non-descending pseudo-supports |
| beam | Solve explicit classroom load models for reactions and displacement | Declare supports, units and idealizations |
| bay | Optimize shelf cuts and combinations with ordered dynamic programming or finite search | Cap combinatorial inputs |
| referring | Evaluate spatial descriptions and interval algebra | Closed vocabulary, bounded nesting |
| tolerance | Propagate geometric error through native predicates | Explicit independence and noise assumptions |
| edits | Check edit scope, rounding and frozen geometry | Exact proposal identity before approval |
| effects | Compare already specified scenes and penalty changes | No proposal execution on a device |
| claims | Verify rule evidence and extract compact witnesses | Bound exact subset enumeration |
| review | Read local scenes and produce JSON and text summaries | Bounded input, no provider call |

[Traceability](REQUIREMENTS.md) · [Data dictionary](DICTIONARY.md) · [Diagrams](MODELS.md)
