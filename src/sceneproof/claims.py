"""Reconstruct concrete witnesses from native verdicts."""

from collections import Counter
from dataclasses import replace
from itertools import combinations

from .constraints import EPS, _stack_path, verify
from .effects import HARD, _values
from .geometry import box, index, overlap, require


def bound_witness(o):
    return [
        (name, extent)
        for name, extent in zip(
            ("left", "bottom", "right", "top"), (-o.x, -o.y, o.right - 1, o.top - 1)
        )
        if extent > 1e-9
    ]


def overlap_witness(a, b):
    require(a.id != b.id)
    area = a.overlap_area(b)
    return (overlap(box(a), box(b)), area, min(1, 40 * area)) if area > 0.0005 else None


def support_refutation(scene, key):
    target = scene.get(key)
    if target.y <= EPS:
        return None
    excluded = {}
    for p in scene.objects:
        if p.id == key:
            continue
        if abs(p.top - target.y) > EPS:
            excluded[p.id] = ("vertical", target.y - p.top)
        elif target.x_overlap(p) <= 0:
            excluded[p.id] = ("horizontal", max(target.x - p.right, p.x - target.right))
        else:
            return None
    return excluded


def stack_path(scene, key):
    path = _stack_path(scene, scene.get(key))
    return path if len(path) > 4 else None


def claim_sheet(scene, claims):
    expected = Counter(
        (rule, keys, round(v, 3)) for (rule, keys), v in _values(scene).items()
    )
    given = Counter(
        (name, tuple(sorted(objects)), severity) for name, objects, severity in claims
    )
    return expected - given, given - expected


def severity_budget(scene, target):
    require(0 <= target <= 100)
    total = 0
    ordered = sorted(verify(scene).violations, key=lambda v: -v.severity)
    for n, v in enumerate(ordered, 1):
        total += v.severity
        if max(0, 100 - 34 * total) < target:
            return ordered[:n]
    return None


def rule_ablation(scene):
    problems = verify(scene).violations
    hard = {v.rule for v in problems if v.rule in HARD and v.severity >= 0.2}
    return hard, {v.rule for v in problems} - hard


def repair_scope(scene):
    defects = [
        set(v.objects)
        for v in verify(scene).violations
        if v.rule in HARD and v.severity >= 0.2
    ]
    required = set().union(*(row for row in defects if len(row) == 1))
    pairs = [row for row in defects if not row & required]
    require(len(set().union(*pairs)) <= 18, "review limit")

    def cover(rows):
        if not rows:
            return set()
        options = [
            {k} | cover([row for row in rows if k not in row]) for k in sorted(rows[0])
        ]
        return min(options, key=len)

    return required | cover(pairs)


def witness_crop(scene, rule, objects):
    require(len(scene.objects) <= 14)
    target = rule, tuple(sorted(objects))
    baseline = _values(scene)
    require(target in baseline)
    keys = set(objects)
    optional = sorted(index(scene).keys() - keys)
    for n in range(len(optional) + 1):
        for extra in combinations(optional, n):
            chosen = keys.union(extra)
            crop = replace(
                scene, objects=tuple(o for o in scene.objects if o.id in chosen)
            )
            matches = _values(crop)
            if (
                matches.get(target) == baseline[target]
                and matches.keys() <= baseline.keys()
            ):
                return crop
    raise ValueError("No witness")


def consistency_panel(scene):
    original = _values(scene)
    reverse = replace(scene, objects=scene.objects[::-1])
    renamed = replace(
        scene, objects=tuple(replace(o, id=str(i)) for i, o in enumerate(scene.objects))
    )
    restored = {
        (rule, tuple(sorted(scene.objects[int(k)].id for k in names))): v
        for (rule, names), v in _values(renamed).items()
    }
    return {"reordered": original != _values(reverse), "renamed": original != restored}
