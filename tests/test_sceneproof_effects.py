import pytest

from sceneproof import effects as m
from sceneproof.constraints import verify
from sceneproof.models import Intervention, Scene, SceneObject
from sceneproof.scene import apply, generate


def test_contrast():
    s = generate()
    t = apply(s, Intervention("remove", "shelf-1"))
    assert m.violation_diff(s, t) == [(("unsupported", ("crate-a",)), None, 1)]
    assert sum(m.penalty_attribution(s, t).values()) == pytest.approx(
        verify(t).score - 100
    )
    assert m.verdict_regions([(s, True), (t, False)]) == (0, 1, True)
    assert m.cost_curve(s, t)[0][2] == 1
    assert m.influence_cone(s, t, "shelf-1") == ({"shelf-1", "crate-a"}, set())
    assert m.coupling(s, "shelf-1") == ({"shelf-1", "crate-a"}, set())
    assert m.contrast_rectangle(s, t) == pytest.approx((0.05, 0, 0.33, 0.67))
    assert [v[2] for v in m.threshold_crossings(s, "crate-b", 0.5)][:2] == [
        "enter",
        "enter",
    ]
    assert m.order_test(
        s,
        Intervention("move", "crate-b", dy=0.1),
        Intervention("move", "crate-b", dy=-0.1),
    )
    with pytest.raises(ValueError):
        m.order_test(
            s, Intervention("remove", "crate-b"), Intervention("move", "crate-a")
        )


def test_alias():
    scenes = [Scene(k, (SceneObject(k, "crate", 0, 0.5, 0.1, 0.1),)) for k in "ab"]
    assert m.score_alias(scenes) == {66: ["a", "b"]}
