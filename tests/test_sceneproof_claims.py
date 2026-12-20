import pytest

from sceneproof import claims as m
from sceneproof.constraints import verify
from sceneproof.models import Scene, SceneObject


def o(k, x, y):
    return SceneObject(k, "crate", x, y, 0.25, 0.125)


def test_evidence():
    s = Scene("s", (o("a", -0.1, 0), o("b", 0, 0), o("c", 0.5, 0.5)))
    assert m.bound_witness(s.get("a")) == [("left", 0.1)]
    assert m.overlap_witness(*s.objects[:2])[1] == pytest.approx(0.01875)
    assert m.support_refutation(s, "c")["a"][0] == "vertical"
    claims = [(v.rule, v.objects, round(v.severity, 3)) for v in verify(s).violations]
    missing, extra = m.claim_sheet(s, [*claims, claims[0]])
    assert not missing and sum(extra.values()) == 1
    assert len(m.severity_budget(s, 75)) == 1
    assert m.rule_ablation(s)[0] == {"unsupported", "interpenetration", "out_of_bounds"}
    assert m.repair_scope(s) == {"a", "c"}
    assert m.witness_crop(s, "unsupported", ["c"]).objects == (s.get("c"),)
    assert not any(m.consistency_panel(s).values())


def test_depth():
    stack = tuple(o(str(i), 0, i * 0.125) for i in range(5))
    short = SceneObject("short", "shelf", 0.2, 0, 0.1, 0.5)
    for objs in ((short, *stack), (*stack, short)):
        s = Scene("s", objs)
        assert m.stack_path(s, "4") == ("4", "3", "2", "1", "0")
        assert any(v.rule == "tall_stack" for v in verify(s).violations)
