"""Side-view support analysis. Each bearing is strictly lower than its load."""

from dataclasses import replace
from itertools import combinations

from .constraints import EPS
from .geometry import TINY, gaps, index, positive, require, segments


def bearing_map(scene):
    objects = index(scene)
    result = {}
    for o in objects.values():
        raw = {
            p.id: (max(o.x, p.x), min(o.right, p.right))
            for p in scene.objects
            if p.y < o.y and abs(p.top - o.y) <= EPS and p.x_overlap(o) > 0
        }
        if o.y <= EPS:
            raw = {None: (o.x, o.right)}
        strips = []
        for a, b in segments([v for pair in raw.values() for v in pair]):
            owners = tuple(sorted(k for k, (x, r) in raw.items() if x < b and r > a))
            if owners:
                strips.append((a, b, owners))
        result[o.id] = strips
    return result


def _parents(scene):
    return {
        k: {owner for _, _, ids in spans for owner in ids}
        for k, spans in bearing_map(scene).items()
    }


def grounded_routes(scene):
    parents = _parents(scene)
    depths = {None: (-1, -1)}
    for o in sorted(scene.objects, key=lambda o: o.y):
        ways = [depths[p] for p in parents[o.id] if depths[p] is not None]
        depths[o.id] = (
            (1 + min(a for a, b in ways), 1 + max(b for a, b in ways)) if ways else None
        )
    del depths[None]
    return depths


def bridge_span(scene, key):
    o = scene.get(key)
    free = gaps(o.x, o.right, [(a, b) for a, b, _ in bearing_map(scene)[key]])
    return [
        (a, b, "overhang" if a == o.x or b == o.right else "bridge") for a, b in free
    ]


def contact_quality(scene, key):
    depths = grounded_routes(scene)
    credit = {}
    for a, b, owners in bearing_map(scene)[key]:
        live = [k for k in owners if k is None or depths[k] is not None]
        for owner in live:
            credit[owner] = credit.get(owner, 0) + (b - a) / len(live)
    return credit


def floor_partition(scene):
    parents = _parents(scene)
    roots = {}
    groups = []
    for o in sorted(scene.objects, key=lambda o: o.y):
        bases = (
            {o.id}
            if None in parents[o.id]
            else set().union(*(roots[k] for k in parents[o.id]))
        )
        roots[o.id] = bases
        if bases:
            joined = set(bases)
            for group in groups[:]:
                if group & joined:
                    joined.update(group)
                    groups.remove(group)
            groups.append(joined)
    return groups


def drop_waves(scene):
    """Each round lowers every ungrounded body by the next gap to a stationary body."""
    index(scene)
    require(
        all(o.y >= 0 for o in scene.objects)
        and all(a.overlap_area(b) <= TINY for a, b in combinations(scene.objects, 2))
    )
    fixed = set()
    events = []
    while len(fixed) < len(scene.objects):
        active = [o for o in scene.objects if o.id not in fixed]
        stops = {
            o.id: min(
                [o.y]
                + [
                    max(0, o.y - p.top)
                    for p in scene.objects
                    if p.id in fixed and p.y < o.y and p.x_overlap(o) > 0
                ]
            )
            for o in active
        }
        distance = min(stops.values())
        scene = replace(
            scene,
            objects=tuple(
                o if o.id in fixed else replace(o, y=max(0, o.y - distance))
                for o in scene.objects
            ),
        )
        landed = {k for k, v in stops.items() if v <= distance + TINY}
        events.append((distance, sorted(landed)))
        fixed.update(landed)
    return scene, events


def shim_plan(gaps_in_ticks, stock):
    require(stock and all(type(x) is int and x > 0 for x in stock))
    require(all(type(n) is int and 0 <= n <= 4096 for n in gaps_in_ticks))
    best = [()]
    for i in range(1, max(gaps_in_ticks, default=0) + 1):
        best.append(
            min(
                (
                    best[i - x] + (x,)
                    for x in sorted(stock)
                    if x <= i and best[i - x] is not None
                ),
                key=len,
                default=None,
            )
        )
    return [best[n] for n in gaps_in_ticks]


def pillar_fit(scene, key, width):
    o = scene.get(key)
    require(o.y > 0)
    positive(width)
    spans = gaps(
        max(0, o.x),
        min(1, o.right),
        [(p.x, p.right) for p in scene.objects if p.y < o.y and p.top > 0],
    )
    return [(a, max(a, b - width)) for a, b in spans if b - a >= width - TINY]


def seam_stagger(courses):
    require(all(row and all(positive(x) for x in row) for row in courses))
    from itertools import accumulate

    seams = [list(accumulate(row[:-1])) for row in courses]
    return [
        (i, x)
        for i, row in enumerate(seams[:-1])
        for x in row
        if any(abs(x - y) <= TINY for y in seams[i + 1])
    ]


def corbel_reach(width, masses):
    """Top to bottom. At each step the loaded center sits above the next right edge."""
    total = reach = 0.0
    for mass in masses:
        total += positive(mass)
        reach += positive(width) * mass / (2 * total)
    return reach
