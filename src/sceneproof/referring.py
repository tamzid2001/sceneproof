"""Closed spatial expression language over rectangle identities."""

from functools import lru_cache
from itertools import combinations, product
from math import atan2, hypot

from .bearing import grounded_routes
from .geometry import TINY, box, center, index, positive, require


def _relation(a, b):
    x, r = a
    y, t = b
    if r < y:
        return "before"
    if r == y:
        return "meets"
    if x > t:
        return "after"
    if x == t:
        return "met_by"
    if x == y:
        if r == t:
            return "equal"
        return "starts" if r < t else "started_by"
    if r == t:
        return "finishes" if x > y else "finished_by"
    if x < y:
        return "contains" if r > t else "overlaps"
    return "during" if r < t else "overlapped_by"


def relation_table(scene):
    objects = index(scene)
    return {
        (a, b): tuple(_relation(box(p)[i::2], box(q)[i::2]) for i in (0, 1))
        for a, p in objects.items()
        for b, q in objects.items()
    }


def spatial_query(scene, expression):
    table = relation_table(scene)
    objects = index(scene)

    def query(expr, depth):
        require(depth < 16 and type(expr) in (tuple, list) and expr)
        op, *args = expr
        if op in ("id", "kind"):
            require(len(args) == 1)
            return {k for k, o in objects.items() if getattr(o, op) == args[0]}
        if op == "not":
            require(len(args) == 1)
            return objects.keys() - query(args[0], depth + 1)
        if op == "and":
            return set(objects).intersection(*(query(a, depth + 1) for a in args))
        require(op in ("some", "all"))
        axis, relation, desc = args
        require(axis in ("x", "y") and relation in _composition()[0])
        candidates = query(desc, depth + 1)
        fn = any if op == "some" else all
        return {
            k
            for k in objects
            if fn(table[k, b]["xy".index(axis)] == relation for b in candidates)
        }

    return query(expression, 0)


def ordinal_group(scene, direction, rank):
    x, y = direction
    require(hypot(x, y) > 0 and type(rank) is int and rank >= 1)
    groups = {}
    for o in scene.objects:
        u, v = center(o)
        groups.setdefault(u * x + v * y, []).append(o.id)
    return sorted(groups[sorted(groups)[rank - 1]]) if rank <= len(groups) else []


def distinguish(scene, key, predicates):
    require(len(predicates) <= 16 and key in index(scene))
    matches = [spatial_query(scene, e) for e in predicates]
    for n in range(len(matches) + 1):
        for subset in combinations(range(len(matches)), n):
            if set(index(scene)).intersection(*(matches[i] for i in subset)) == {key}:
                return subset
    return None


@lru_cache(None)
def _composition():
    spans = list(combinations(range(6), 2))
    table = {}
    for a, b, c in product(spans, repeat=3):
        table.setdefault((_relation(a, b), _relation(b, c)), set()).add(_relation(a, c))
    return {x for x, y in table}, table


def spatial_converse(names, claims):
    labels, table = _composition()
    require(0 < len(set(names)) == len(names) <= 24)
    result = {
        (i, j): ({"equal"} if i == j else labels.copy()) for i in names for j in names
    }
    for i, j, kind in claims:
        require((i, j) in result and kind in labels)
        result[i, j] &= {kind}
    inverse = {a: b for (a, b), possible in table.items() if "equal" in possible}
    changed = True
    while changed:
        for a, b in product(names, repeat=2):
            rev = {inverse[label] for label in result[a, b]}
            if not result[b, a] <= rev:
                result[b, a] &= rev
                changed = True
        changed = False
        for i, j, k in product(names, repeat=3):
            implied = set().union(
                *(table[a, b] for a in result[i, j] for b in result[j, k])
            )
            narrowed = result[i, k] & implied
            if not narrowed:
                return None
            if result[i, k] != narrowed:
                result[i, k] = narrowed
                changed = True
    return result


def viewer_frame(scene, origin, forward):
    a, b = forward
    scale = positive(hypot(a, b))

    def project(x, y):
        return (a * x + b * y) / scale, (a * y - b * x) / scale

    return {
        k: project(o.cx - origin[0], o.y + o.h / 2 - origin[1])
        for k, o in index(scene).items()
    }


def pointed_target(scene, origin, forward, angle):
    require(0 <= angle <= 1.571)
    views = viewer_frame(scene, origin, forward)
    return sorted(
        (abs(atan2(y, x)), k)
        for k, (x, y) in views.items()
        if x > 0 and abs(atan2(y, x)) <= angle
    )


def between_score(scene, key, left, right, width):
    x, y = center(scene.get(left))
    u, v = center(scene.get(right))
    d = positive(hypot(u - x, v - y))
    along, offset = viewer_frame(scene, (x, y), (u - x, v - y))[key]
    return 0 <= along <= d and abs(offset) <= positive(width), along / d, offset


def set_reference(scene, a, b):
    choices = []
    for i, j in combinations(sorted(index(scene).keys() - {a, b}), 2):
        x, y = center(scene.get(i))
        u, v = center(scene.get(j))
        if hypot(u - x, v - y) <= TINY:
            continue
        points = viewer_frame(scene, (x, y), (u - x, v - y))
        m, n = points[a][1], points[b][1]
        if m * n < 0:
            choices.append((min(abs(m), abs(n)), i, j))
    return max(choices, default=None)


def utterance(scene):
    depths = grounded_routes(scene)
    rows = []
    for height in sorted({o.y for o in scene.objects}):
        row = sorted(
            (o for o in scene.objects if o.y == height), key=lambda o: (o.x, o.id)
        )
        items = [
            f"{o.kind} {o.id} ({'suspended' if depths[o.id] is None else 'floor' if depths[o.id] == (0, 0) else 'supported'})"
            for o in row
        ]
        rows.append(f"At {height:g} from left to right, " + ", ".join(items) + ".")
    return rows
