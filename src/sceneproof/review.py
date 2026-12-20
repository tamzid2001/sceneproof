"""Read-only review workflows. No provider access or remote input."""

import json
from itertools import combinations
from math import dist

from .bearing import grounded_routes
from .claims import repair_scope
from .constraints import verify
from .effects import contrast_rectangle, penalty_attribution, violation_diff
from .geometry import TINY, center, envelope, index, number, positive, require
from .referring import utterance
from .scene import supplied_scene
from .section import coverage_area, max_bay, partition_match


def neighbor_retention(first, second, rank=1):
    a, b = index(first), index(second)
    keys = sorted(a.keys() & b.keys())
    require(type(rank) is int and 1 <= rank < len(keys))

    def cohort(k, items):
        values = {j: dist(center(items[j]), center(items[k])) for j in keys if k != j}
        cutoff = sorted(values.values())[rank - 1]
        return {j for j, d in values.items() if d <= cutoff + TINY}

    out = {}
    for k in keys:
        x, y = cohort(k, a), cohort(k, b)
        out[k] = len(x & y) / len(x | y)
    return out


def parallax_order(scene, k, j, rail_height):
    (x, y), (u, v) = center(scene.get(k)), center(scene.get(j))
    require(k != j and number(rail_height) < min(y, v))
    if y == v:
        return "tied" if x == u else None
    return x - (u - x) * (y - rail_height) / (v - y)


def split_evidence(first, key, second, parts):
    o = first.get(key)
    require(len(set(parts)) == len(parts) > 1)
    pieces = [second.get(k) for k in parts]
    return (
        all(
            p.kind == o.kind
            and o.x <= p.x
            and o.y <= p.y
            and p.right <= o.right
            and p.top <= o.top
            for p in pieces
        )
        and not any(a.overlap_area(b) > 0 for a, b in combinations(pieces, 2))
        and abs(sum(p.w * p.h for p in pieces) - o.w * o.h) <= TINY * o.w * o.h
    )


def viewport_fit(first, second, names, aspect, padding):
    require(number(padding) >= 0)
    positive(aspect)
    x, y, r, t = envelope([s.get(k) for k in names for s in (first, second)])
    h = max(t - y + 2 * padding, (r - x + 2 * padding) / aspect)
    w = h * aspect
    return ((x + r - w) / 2, (y + t - h) / 2, (x + r + w) / 2, (y + t + h) / 2)


def identity_key(first, second):
    require(len(first.objects) == len(second.objects) > 0)
    columns = ("kind", "x", "y", "w", "h")
    for size in range(1, 6):
        for fields in combinations(columns, size):

            def lookup(scene, fields=fields):
                return {
                    tuple(getattr(o, f) for f in fields): o.id for o in scene.objects
                }

            a, b = lookup(first), lookup(second)
            if len(a) == len(first.objects) and a.keys() == b.keys():
                return fields, {a[key]: b[key] for key in a}
    return None


def stage_text(scene, width=40, height=16):
    require(
        type(width) is int
        and type(height) is int
        and 1 <= width <= 160
        and 1 <= height <= 80
    )
    marks = {k: str(i + 1) for i, k in enumerate(sorted(index(scene)))}
    rows = []
    for j in reversed(range(height)):
        line = []
        for i in range(width):
            x, y = (i + 0.5) / width, (j + 0.5) / height
            keys = [
                o.id for o in scene.objects if o.x <= x < o.right and o.y <= y < o.top
            ]
            symbol = "*" if len(keys) > 1 else marks[keys[0]] if keys else "."
            line.append(symbol.rjust(2))
        rows.append(" ".join(line))
    return "\n".join(
        [*rows, ". empty, * overlap", *[f"{mark} {k}" for k, mark in marks.items()]]
    )


def scene_document(data):
    require(
        isinstance(data, bytes) and 0 < len(data) <= 65536,
        "Scene input must be 1 to 65536 bytes",
    )

    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate JSON field")
        return dict(pairs)

    try:
        return supplied_scene(
            json.loads(data.decode("utf-8"), object_pairs_hook=unique)
        )
    except RecursionError as exc:
        raise ValueError("Scene nesting exceeds limit") from exc


def scene_packet(scene):
    try:
        scope = sorted(repair_scope(scene))
    except ValueError:
        scope = None
    return {
        "fingerprint": scene.fingerprint(),
        "verdict": verify(scene).to_dict(),
        "area_by_depth": coverage_area(scene),
        "empty_bay": max_bay(scene),
        "depths": grounded_routes(scene),
        "review": scope,
        "tour": utterance(scene),
        "map": stage_text(scene),
        "limits": "Advisory normalized 2D model. Map samples cell centers. Null review exceeds exact search limit.",
    }


def compare_packet(first, second):
    a, b = index(first), index(second)
    matrix = partition_match(first, second)
    return {
        "before": scene_packet(first),
        "after": scene_packet(second),
        "added": sorted(b.keys() - a.keys()),
        "removed": sorted(a.keys() - b.keys()),
        "changed": sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
        "focus": contrast_rectangle(first, second),
        "defects": violation_diff(first, second),
        "contributions": penalty_attribution(first, second),
        "semantic_disagreement": sum(v for (x, y), v in matrix.items() if x != y),
    }


def stage_ruler(scene):
    tracks = []
    for o in sorted(scene.objects, key=lambda o: (o.x, o.id)):
        row = next((line for line in tracks if line[-1][2] <= o.x), None)
        if row is None:
            row = []
            tracks.append(row)
        row.append((o.id, o.x, o.right))
    return tracks
