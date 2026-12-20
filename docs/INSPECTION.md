# Inspect a local scene

From the root on Python 3.10 or newer, try these commands.

```bash
PYTHONPATH=src python -m sceneproof inspect examples/scene.json
PYTHONPATH=src python -m sceneproof inspect - --compare examples/scene.json < examples/scene.json
```

Use `--compare` with an edited file for a before/after report. Compare the `changed` IDs, inspect the `defects` rows, and use `contributions` to see which rules account for the score change. In the text map, a dot is empty and an asterisk indicates overlapping objects. Sampling can miss narrow objects. The numbered legend, tour and continuous geometry remain available. The verifier determines feasibility. The advisory diagnostics help explain it.

These commands exit 0 for a feasible last scene, 1 for infeasibility and 2 for invalid input. Use printable unique names, the kinds in `models.py` and the layout shown in the fixture. Keep each UTF-8 JSON file at or below 65536 bytes. No key or model is used.

## Inspect a proposed move in Python

```python
from sceneproof.engine import Engine
from sceneproof.models import Intervention
from sceneproof.review import compare_packet
from sceneproof.scene import generate
from sceneproof.referring import spatial_query

first = generate()
assert spatial_query(first, ("kind", "robot")) == {"robot-1"}
report = Engine().run(first, Intervention("move", "crate-b", dx=.7), explain=False)
packet = compare_packet(first, report.intervened_scene)
assert packet["changed"] == ["crate-b"]
assert not packet["after"]["verdict"]["feasible"]
assert packet["contributions"]["out_of_bounds"] == -34
```

Human and vehicle edits and removals require a named human decision. A change to the proposal needs its own decision. A name is a local assertion, not authenticated identity. The normal demo and original API may use the existing optional explanation provider. Use inspection for a strictly offline review.

[Module guide and test examples](analysis/REQUIREMENTS.md) · [Assumptions](analysis/DICTIONARY.md) · [Original limitations](../LIMITATIONS.md)
