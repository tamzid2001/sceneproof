import pytest

from sceneproof import beam as m


def test_beam():
    loads = [(1, 12)]
    assert m.two_bearings(0, 2, loads) == (6, 6)
    assert m.beam_diagram(0, 2, loads)[1] == (1, -6, 6)
    assert m.elastic_profile(2, 1, loads, [0, 1, 2]) == [0, 2, 0]
    assert m.jack_height(2, 1, loads, 1, 1, 3) == (6, 2)
    assert m.tip_payload(0, 2, loads, 3) == 12
    assert m.reaction_inverse(2, (4, 6), (4, 6)) == (0.8, 1.2)
    with pytest.raises(ValueError):
        m.elastic_profile(1, 1, loads, [2])
    assert m.cantilever_stock(1, 1, 1, 10, 1, [(1, 1), (1, 2)]) == (1, 2)


def test_pads():
    assert m.pad_fit([(0, 1), (2, 1), (8, 1)], 4) == (3, [3, 1, 0])
    for c in (1, 2, 3, 5, 7, 8, 9):
        x, y, a, b = m.pressure_patch(10, 2, c)
        assert (y - x) * (a + b) / 2 == pytest.approx(2)
        assert x + (y - x) * (a + 2 * b) / (3 * (a + b)) == pytest.approx(c)
    assert m.hanger_split((-1, 1), (1, 1), (0, 0), 2) == pytest.approx([2**0.5] * 2)
