"""Separate native verdict changes from changes in reported object geometry."""

from collections import defaultdict
from itertools import combinations
from math import comb, inf

from .bearing import _parents
from .constraints import verify
from .edits import proposal
from .geometry import box, envelope, index, number, require
from .scene import apply


def _values(s):
    return {
        (v.rule, tuple(sorted(v.objects))): v.severity for v in verify(s).violations
    }


def violation_diff(first, second):
    a, b = _values(first), _values(second)
    return [
        (k, a.get(k), b.get(k))
        for k in sorted(a.keys() | b.keys())
        if a.get(k) != b.get(k)
    ]


def penalty_attribution(first, second):
    base = sum(_values(first).values())
    delta = defaultdict(float)
    for (rule, _), a, b in violation_diff(first, second):
        delta[rule] += (b or 0) - (a or 0)

    def score(total):
        return max(0, 100 - 34 * total)

    result = {}
    n = len(delta)
    for rule in delta:
        value = 0
        for k in range(n):
            for subset in combinations(sorted(delta.keys() - {rule}), k):
                x = base + sum(delta[j] for j in subset)
                value += (score(x + delta[rule]) - score(x)) / (n * comb(n - 1, k))
        result[rule] = value
    return result


HARD = {"unsupported", "out_of_bounds", "interpenetration"}


def verdict_regions(labels):
    lower = -1
    high = 1
    for scene, feasible in labels:
        worst = max(
            (v.severity for v in verify(scene).violations if v.rule in HARD), default=-1
        )
        if feasible:
            lower = max(lower, worst)
        else:
            high = min(high, worst)
    if high < 0 or high <= lower:
        return None
    return max(0, lower), high, lower < 0


def cost_curve(a, b):
    p, q = [sum(_values(s).values()) for s in (a, b)]
    breaks = sorted({0, inf, *[100 / x for x in (p, q) if x > 0]})
    out = []
    for i, l in enumerate(breaks[:-1]):
        r = breaks[i + 1]
        out.append(
            (
                l,
                r,
                0
                if p == q or (min(p, q) > 0 and l >= 100 / min(p, q))
                else 1
                if p < q
                else -1,
            )
        )
    return out


def influence_cone(first, second, key):
    context = {key}
    pairs = set()
    for s in (first, second):
        parents = _parents(s)
        while True:
            extra = {k for k, v in parents.items() if v & context}
            if extra <= context:
                break
            context.update(extra)
        for a, b in combinations(s.objects, 2):
            if key in (a.id, b.id) and a.overlap_area(b) > 0.0005:
                pairs.add(a.id if b.id == key else b.id)
    return context, pairs


def coupling(scene, key):
    parents = _parents(scene)
    require(key in parents)
    carried = {key}
    while True:
        links = {k for k, p in parents.items() if p & carried and k not in carried}
        extra = {k for k in links if parents[k] <= carried}
        if not extra:
            return carried, links
        carried.update(extra)


def order_test(scene, a, b):
    def change(s, iv):
        e = proposal(s, iv)
        require(e.action in ("move", "resize") and not e.sensitive)
        return apply(s, e)

    first = index(change(change(scene, a), b))
    second = index(change(change(scene, b), a))
    return {
        k: (box(first[k]), box(second[k]))
        for k in sorted(first)
        if first[k] != second[k]
    }


def contrast_rectangle(first, second):
    a, b = index(first), index(second)
    keys = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    for (_, ids), _, _ in violation_diff(first, second):
        keys.update(ids)
    return (
        envelope([o for s in (first, second) for o in s.objects if o.id in keys])
        if keys
        else None
    )


def threshold_crossings(scene, key, dx):
    o = scene.get(key)
    require(number(dx) != 0)
    events = []
    for p in scene.objects:
        h = min(o.top, p.top) - max(o.y, p.y)
        if p.id == key or min(o.w, p.w) * h <= 0.0005:
            continue
        a, b = sorted(
            ((p.x + 0.0005 / h - o.right) / dx, (p.right - 0.0005 / h - o.x) / dx)
        )
        if 0 <= a < 1:
            events.append((a, p.id, "enter"))
        if 0 < b <= 1:
            events.append((b, p.id, "exit"))
    return sorted(events)


def score_alias(scenes):
    buckets = defaultdict(list)
    for scene in scenes:
        buckets[verify(scene).to_dict()["score"]].append(
            (scene.id, tuple(sorted(_values(scene).items())))
        )
    return {
        k: [name for name, _ in rows]
        for k, rows in buckets.items()
        if len({value for _, value in rows}) > 1
    }
