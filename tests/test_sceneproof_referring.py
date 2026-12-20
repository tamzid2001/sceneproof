from sceneproof import referring as m
from sceneproof.models import Scene, SceneObject


def test_reference():
    s = Scene(
        "s",
        tuple(
            SceneObject(k, "crate", x, y, 0.25, 0.25)
            for k, (x, y) in zip(
                "abcd", [(0, 0.25), (0.5, 0.25), (0.25, 0), (0.25, 0.5)]
            )
        ),
    )
    assert m.relation_table(s)["a", "c"] == ("meets", "met_by")
    query = ("some", "x", "before", ("id", "b"))
    assert m.spatial_query(s, ("and", query, ("kind", "crate"))) == {"a"}
    assert m.ordinal_group(s, (1, 0), 2) == ["c", "d"]
    assert m.distinguish(s, "a", [("kind", "crate"), query]) == (1,)
    assert m.viewer_frame(s, (0.125, 0.375), (1, 0))["b"] == (0.5, 0)
    assert m.pointed_target(s, (0.125, 0.375), (1, 0), 0) == [(0, "b")]
    assert m.between_score(s, "d", "a", "b", 0.3) == (True, 0.5, 0.25)
    assert m.set_reference(s, "a", "b") == (0.25, "c", "d")
    assert "suspended" in m.utterance(s)[1]


def test_algebra():
    edges = [("a", "b", "before"), ("b", "c", "meets")]
    result = m.spatial_converse("abc", edges)
    assert result["a", "c"] == {"before"} and result["c", "a"] == {"after"}
    assert m.spatial_converse("abc", [*edges, ("c", "a", "before")]) is None
