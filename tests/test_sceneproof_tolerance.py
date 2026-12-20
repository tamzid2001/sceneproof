import pytest

from sceneproof import tolerance as m
from sceneproof.models import Scene, SceneObject


def o(k, x, y, w=0.25):
    return SceneObject(k, "crate", x, y, w, 0.25)


def test_ranges():
    a = o("a", 0, 0)
    b = o("b", 0.25, 0)
    assert m.collision_envelope(a, b, 0.125, 0) == (0, 0.03125, "possible")
    assert m.contact_window(o("z", 0, 0.25), a, 0.01, 0.022) == pytest.approx(0.5)
    scene = Scene("s", (a, b))
    assert m.bias_window(scene) == [(0, 0.5), (0, 0.75)]
    assert m.edge_quantization(scene) == 3
    assert m.anchor_fit([(0, 1), (1, 3), (2, 5)]) == (0, 2, 1)
    assert m.identity_radius(a, b, (1, 0)) == 0.125
    assert m.stage_probability(a, 0.01, 0.01) == pytest.approx(0.25)
    assert m.consensus_box([a, b]) == ((0.125, 0, 0.375, 0.25), 0.125)
    with pytest.raises(ValueError):
        m.identity_radius(a, b, (0, 0))


def test_shared():
    s = Scene(
        "s",
        (
            o("base", 0, 0, 0.5),
            o("b", 0, 0.25),
            o("c", 0.25, 0.25),
            o("top", 0, 0.5, 0.5),
        ),
    )
    assert m.support_posterior(s, {"base": 0.5, "b": 0.5, "c": 0.5})["top"] == 0.375
    atoms, density = m.jitter_spectrum(1, 2, -2, 2)
    assert (
        atoms == {0: 0.25, 1: 0.25} and sum((b - a) * v for a, b, v in density) == 0.5
    )
