import json
from dataclasses import replace

import pytest

from sceneproof import review as m
from sceneproof.cli import main
from sceneproof.models import Scene, SceneObject
from sceneproof.scene import Intervention, apply, generate


def test_layout():
    s = generate()
    assert set(m.neighbor_retention(s, s).values()) == {1}
    assert m.parallax_order(s, "crate-a", "crate-b", 0) is not None
    assert m.identity_key(s, s)[1]["crate-a"] == "crate-a"
    assert m.viewport_fit(s, s, ["crate-a"], 1, 0) == pytest.approx(
        (0.08, 0.55, 0.2, 0.67)
    )
    assert len(m.stage_ruler(s)) == 2
    o = SceneObject("a", "crate", 0, 0, 0.5, 0.25)
    t = Scene("t", (replace(o, id="b", w=0.25), replace(o, id="c", x=0.25, w=0.25)))
    assert m.split_evidence(Scene("s", (o,)), "a", t, ["c", "b"])
    assert ". empty" in m.stage_text(s)


def test_read(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    s = generate()
    a = json.dumps(s.to_dict()).encode()
    t = apply(s, Intervention("move", "crate-b", 0.7))
    assert m.scene_document(a).id == s.id
    assert m.scene_packet(t)["review"] == ["crate-b"]
    assert m.compare_packet(s, t)["changed"] == ["crate-b"]
    with pytest.raises(ValueError):
        m.scene_document(b'{"id":1,"id":2}')
    path = tmp_path / "scene.json"
    path.write_bytes(a)
    assert main(["inspect", str(path), "--compare", str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["changed"] == []
    path.write_text(json.dumps(t.to_dict()))
    assert main(["inspect", str(path)]) == 1
    path.write_text("abc")
    assert main(["inspect", str(path)]) == 2
    assert main(["counterfactual", "--dx", "0.9"]) == 1
