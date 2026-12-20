import pytest

from sceneproof import section as m
from sceneproof.models import Scene, SceneObject


def obj(k, *args):
    return SceneObject(k, "crate", *args)


def test_solid():
    s = m.pixel_scene("bay", [("x", "crate", 10, 10, 5, 10)], (10, 10, 10, 10))
    assert s.get("x").y == 0
    assert len(m.occupancy_cells(s)) == 2
    assert m.coverage_area(s) == {1: 0.5, 0: 0.5}
    assert len(m.exposed_faces(s)) == 4
    assert m.max_bay(s) == (0.5, (0.5, 0, 1, 1))
    assert m.skyline(s)[0] == (0, 0.5, 1, ("x",))
    assert m.section_moments(s)[0] == (0.25, 0.5)
    assert m.partition_match(s, s)[("crate",), ("crate",)] == 0.5
    with pytest.raises(ValueError):
        m.pixel_scene("s", [], (0, 0, 0, 1))


def test_void():
    s = Scene(
        "ring",
        (
            obj("l", 0, 0, 0.25, 1),
            obj("r", 0.75, 0, 0.25, 1),
            obj("t", 0.25, 0.75, 0.5, 0.25),
            obj("b", 0.25, 0, 0.5, 0.25),
        ),
    )
    assert m.sealed_voids(s) == [(0.25, ["b", "l", "r", "t"])]
    assert m.guillotine(s)["axis"] == "x"
    bad = Scene("t", tuple(obj(str(i), 0, 0, 1, 1) for i in range(3)))
    assert len(m.guillotine(bad)["inseparable"]) == 3 and m.coverage_area(bad) == {3: 1}


def test_seeded_grid_oracle():
    from random import Random

    rng = Random(34)
    for _ in range(100):
        items = []
        for i in range(7):
            x, y = rng.randrange(6), rng.randrange(6)
            items.append(
                obj(
                    str(i),
                    x / 8,
                    y / 8,
                    rng.randrange(1, 4) / 8,
                    rng.randrange(1, 4) / 8,
                )
            )
        s = Scene("check", tuple(items))
        grid = [
            [
                sum(o.x <= x / 8 < o.right and o.y <= y / 8 < o.top for o in items)
                for x in range(8)
            ]
            for y in range(8)
        ]
        counts = {}
        for row in grid:
            for n in row:
                counts[n] = counts.get(n, 0) + 1 / 64
        assert m.coverage_area(s) == counts
        expected = 0
        for x in range(8):
            for y in range(8):
                r = 8
                for t in range(y, 8):
                    r = next((i for i in range(x, r) if grid[t][i]), r)
                    expected = max(expected, (t - y + 1) * (r - x))
        assert m.max_bay(s)[0] == expected / 64
