"""Passive edit descriptions and proof predicates. Execute proposals only through Engine."""

import json
from dataclasses import asdict, replace

from .geometry import box, index, number, overlap, positive, require
from .models import KINDS, Intervention
from .scene import apply


def proposal(scene, iv):
    objects = index(scene)
    require(
        isinstance(iv, Intervention)
        and iv.action in ("move", "resize", "remove", "add"),
        "invalid action",
    )
    k = iv.object_id
    require(
        isinstance(k, str) and k.strip() == k and k.isprintable() and 0 < len(k) <= 80
    )
    require(
        all(abs(number(v)) <= 2 for v in (iv.dx, iv.dy))
        and all(0 <= number(v) <= 2 for v in (iv.w, iv.h))
    )
    if iv.action == "add":
        require(k not in objects and len(objects) < 64 and iv.kind in KINDS)
        return iv
    require(k in objects, "unknown object")
    return replace(iv, kind=objects[k].kind)


def approval_scope(scene, iv):
    canonical = proposal(scene, iv)
    if not canonical.sensitive:
        return None
    return (
        scene.fingerprint()
        + ":"
        + json.dumps(asdict(canonical), sort_keys=True, separators=(",", ":"))
    )


def edit_script(before, after):
    """Shortest by object identity. Scene names and tuple reordering are metadata."""
    a, b = index(before), index(after)
    edits = [
        Intervention("remove", k)
        for k in sorted(a)
        if k not in b or a[k].kind != b[k].kind
    ]
    for k in sorted(b):
        o = b[k]
        if k not in a or a[k].kind != o.kind:
            # The add tool anchors at x=0.5. More negative positions require one move.
            x = max(-1.5, o.x)
            edits.append(Intervention("add", k, x - 0.5, o.y, o.w, o.h, o.kind))
            if x != o.x:
                edits.append(Intervention("move", k, o.x - x, 0))
            continue
        prev = a[k]
        if (prev.x, prev.y) != (o.x, o.y):
            if max(abs(o.x - prev.x), abs(o.y - prev.y)) > 2:
                if o.x >= -1.5:
                    edits.extend(
                        [
                            Intervention("remove", k),
                            Intervention("add", k, o.x - 0.5, o.y, o.w, o.h, o.kind),
                        ]
                    )
                    continue
                edits.append(Intervention("move", k, -prev.x, -prev.y))
                edits.append(Intervention("move", k, o.x, o.y))
            else:
                edits.append(Intervention("move", k, o.x - prev.x, o.y - prev.y))
        if (prev.w, prev.h) != (o.w, o.h):
            edits.append(Intervention("resize", k, w=o.w, h=o.h))
    current = before
    for e in edits:
        try:
            current = apply(current, proposal(current, e))
        except ValueError:
            return None
    return edits if index(current) == b else None


def clamp_history(ticks):
    cumulative = low = 0
    for delta in ticks:
        require(type(delta) is int)
        cumulative += delta
        low = min(low, cumulative)
    return cumulative, cumulative - low


def frozen_regions(before, after, zones):
    def view(scene):
        return {
            (i, k): (o.kind, crop)
            for i, z in enumerate(zones)
            for k, o in index(scene).items()
            if (crop := overlap(z, box(o)))
        }

    require(all(x < r and y < t for x, y, r, t in zones))
    a, b = view(before), view(after)
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def resize_pivot(o, w, h, anchor):
    fx, fy = anchor
    require(0 <= fx <= 1 and 0 <= fy <= 1)
    dx = (o.w - positive(w)) * fx
    dy = (o.h - positive(h)) * fy
    return (dx, dy), (
        round(o.x + dx, 4) - (o.x + dx),
        round(max(0, o.y + dy), 4) - (o.y + dy),
    )


def drag_domain(scene, key):
    o = scene.get(key)
    if o.w > 1 or o.y < 0 or o.top > 1:
        return []
    ranges = [(0, 1 - o.w)]
    for p in scene.objects:
        h = min(o.top, p.top) - max(o.y, p.y)
        if p.id == key or h <= 0 or min(p.w, o.w) * h <= 0.0005:
            continue
        a, b = p.x + 0.0005 / h - o.w, p.right - 0.0005 / h
        ranges = [
            (l, r)
            for lo, hi in ranges
            for l, r in [(lo, min(hi, a)), (max(lo, b), hi)]
            if l <= r
        ]
    return ranges


def stretch_domain(scene, key):
    o = scene.get(key)
    require(0 <= o.x < 1 and 0 <= o.y < 1)
    lo = 0.0
    hi = min((1 - o.x) / o.w, (1 - o.y) / o.h)
    for _ in range(60):
        scale = (lo + hi) / 2
        q = replace(o, w=o.w * scale, h=o.h * scale)
        if any(q.overlap_area(p) > 0.0005 for p in scene.objects if p.id != key):
            hi = scale
        else:
            lo = scale
    return lo


def undo_patch(scene, iv):
    proposal(scene, iv)
    pos = next(
        (i for i, o in enumerate(scene.objects) if o.id == iv.object_id),
        len(scene.objects),
    )
    return (
        scene.id,
        pos,
        iv.object_id,
        scene.objects[pos] if pos < len(scene.objects) else None,
    )


def restore(scene, patch):
    name, pos, key, old = patch
    objects = [o for o in scene.objects if o.id != key]
    if old is not None:
        objects.insert(pos, old)
    return replace(scene, id=name, objects=tuple(objects))


def intent_receipt(before, after, iv):
    return after == apply(before, proposal(before, iv))
