import pytest

from sceneproof import bay as m
from sceneproof.scene import generate


def test_modes():
    assert m.free_rails(generate(), "shelf-1", 0.05)[0] == (0.05, 0.08)
    assert m.lift_chain(generate(), "crate-a")
    assert m.rack_pitch([3, 2], 2, 1) == ([0, 4], 8)
    assert m.divider_cuts(10, [(0, 3), (6, 10)], [3, 5, 6]) == [5]
    assert m.divider_cuts(10, [(0, 6), (5, 10)], [5]) is None
    assert m.support_spacing(12, [1, 3, 6, 9, 11], 2, 5) == [1, 6, 11]
    assert m.support_spacing(12, [1, 11], 1, 5) is None
    assert m.pallet_fill(6, 5, 2, 3)[0] == 5


def test_order():
    assert m.exchange_buffer([(0, 2, [2]), (1, 3, [3]), (2, 4, [2])], [3, 2]) == (
        (1, 0),
        (0, 0),
        (1, 0),
    )
    assert m.exchange_buffer([(0, 1, [5])], [2]) is None
    assert m.shelf_merge("ac", "b", dict.fromkeys("abc", 1), {("a", "c"): 2}) == (
        3,
        ("a", "b", "c"),
    )
    assert m.cut_list(10, [4, 4, 5, 5], 1)[0] == 2
    with pytest.raises(ValueError):
        m.cut_list(1, [2], 0)
    assert m.retrieval_cost({"x": 4, "y": 3}, {"x": 4, "y": 2}) == (["y", "x"], 8)
