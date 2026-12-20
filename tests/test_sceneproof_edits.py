import pytest

from sceneproof import edits as m
from sceneproof.engine import ApprovalRequired, Engine
from sceneproof.models import Intervention, Scene, SceneObject
from sceneproof.scene import apply, generate


def test_guard():
    s = Scene("s", (SceneObject("person", "human", 0, 0, 0.1, 0.2),))
    iv = Intervention("move", "person", 0.1)
    assert m.proposal(s, iv).kind == "human"
    assert m.approval_scope(s, iv) != m.approval_scope(
        s, Intervention("move", "person", 0.2)
    )
    engine = Engine()
    with pytest.raises(ApprovalRequired):
        engine.run(s, iv, explain=False)
    with pytest.raises(ApprovalRequired):
        engine.run(s, iv, "   ", True, explain=False)
    engine.run(s, iv, "operator", True, explain=False)
    with pytest.raises(ApprovalRequired):
        engine.run(s, Intervention("move", "person", 0.2), explain=False)
    for e in [
        Intervention("add", "person"),
        Intervention("move", "?"),
        Intervention("resize", "person", w=-1),
    ]:
        with pytest.raises(ValueError):
            m.proposal(s, e)


def test_reasoning():
    s = generate()
    iv = Intervention("move", "crate-a", -0.05)
    t = apply(s, iv)
    assert m.intent_receipt(s, t, iv)
    assert m.restore(t, m.undo_patch(s, iv)) == s
    assert len(m.edit_script(s, t)) == 1
    assert m.clamp_history([-3, 1]) == (-2, 1)
    assert m.frozen_regions(s, t, [(0, 0.55, 0.06, 0.9)]) == [(0, "crate-a")]
    assert m.resize_pivot(s.get("crate-a"), 0.1, 0.1, (0, 0)) == ((0, 0), (0, 0))
    assert m.drag_domain(s, "crate-a") == [(0, 0.88)]
    assert m.stretch_domain(s, "crate-a") == pytest.approx(3.75)


def test_long_moves_and_ground_grid():
    from dataclasses import replace

    before = Scene("original", (SceneObject("a", "crate", 2, 0, 0.25, 0.25),))
    for x in (-1.5, -2):
        after = Scene("new", (replace(before.objects[0], x=x),))
        script = m.edit_script(before, after)
        assert len(script) == 2
        current = before
        for op in script:
            current = apply(current, op)
        assert current.objects == after.objects
    assert (
        m.edit_script(before, Scene("new", (replace(before.objects[0], y=-1),))) is None
    )
