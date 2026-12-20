import pytest

from sceneproof import bearing as m
from sceneproof.models import Scene, SceneObject


def o(k, x, y, w):
    return SceneObject(k, "crate", x, y, w, 0.25)


def test_arch():
    scene = Scene(
        "bridge", (o("a", 0, 0, 0.25), o("b", 0.75, 0, 0.25), o("c", 0, 0.25, 1))
    )
    assert len(m.bearing_map(scene)["c"]) == 2
    assert m.grounded_routes(scene)["c"] == (1, 1)
    assert m.bridge_span(scene, "c") == [(0.25, 0.75, "bridge")]
    assert m.contact_quality(scene, "c") == {"a": 0.25, "b": 0.25}
    assert m.floor_partition(scene) == [{"a", "b"}]
    assert m.pillar_fit(scene, "c", 0.25) == [(0.25, 0.5)]
    assert m.corbel_reach(1, [1, 1]) == 0.75
    assert m.seam_stagger([[1, 1, 2], [2, 2]]) == [(0, 2)]
    assert m.shim_plan([3, 6], [2, 3, 4]) == [(3,), (4, 2)]


def test_settle():
    s = Scene("s", (o("a", 0, 0.25, 0.25), o("b", 0, 0.75, 0.25)))
    assert not m.grounded_routes(s)["a"]
    final, events = m.drop_waves(s)
    assert events == [(0.25, ["a"]), (0.25, ["b"])] and final.get("b").y == 0.25
    with pytest.raises(ValueError):
        m.drop_waves(Scene("x", (o("a", 0, 0, 0.25), o("b", 0, 0, 0.25))))
