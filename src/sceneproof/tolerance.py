"""Uncertainty calculations under explicitly stated error models."""

from itertools import combinations, product
from statistics import NormalDist

from .bearing import _parents
from .constraints import EPS
from .geometry import box, index, number, positive, require, segments


def _length(x, w, a, b):
    return max(0, min(x + w, b) - max(x, a))


def collision_envelope(a, b, dx, dy):
    limits = []
    for (x, r), (u, v), error in [
        (box(a)[::2], box(b)[::2], dx),
        (box(a)[1::2], box(b)[1::2], dy),
    ]:
        require(number(error) >= 0)
        candidates = [
            _length(i, r - x, u, v)
            for i in (x - error, x + error, u, v - (r - x))
            if x - error <= i <= x + error
        ]
        limits.append((min(candidates), max(candidates)))
    low, high = [limits[0][i] * limits[1][i] for i in (0, 1)]
    return (
        low,
        high,
        ("certain" if low > 0.0005 else "possible" if high > 0.0005 else "clear"),
    )


def contact_window(load, base, dx, dy):
    x = _length(load.x - positive(dx), 2 * dx, base.x - load.w, base.right) / (2 * dx)
    y = _length(load.y - positive(dy), 2 * dy, base.top - EPS, base.top + EPS) / (
        2 * dy
    )
    return x * y


def bias_window(scene):
    require(index(scene))
    bounds = [
        (
            max(-box(o)[i] for o in scene.objects),
            min(1 - box(o)[i + 2] for o in scene.objects),
        )
        for i in (0, 1)
    ]
    return bounds if all(x <= y for x, y in bounds) else None


def edge_quantization(scene, limit=4096):
    require(type(limit) is int and 1 <= limit <= 65536)
    pairs = [
        (a, b)
        for i in (0, 1)
        for a, b in segments([v for o in scene.objects for v in box(o)[i::2]])
    ]
    return next(
        (
            n
            for n in range(1, limit + 1)
            if all(round(x * n) < round(y * n) for x, y in pairs)
        ),
        None,
    )


def anchor_fit(landmarks):
    """Minimax nonnegative scale plus shift for a single coordinate axis."""
    require(2 <= len(landmarks) <= 48)
    slopes = {0.0}
    for (x, y), (u, v) in combinations(landmarks, 2):
        if number(x) != number(u):
            slopes.add(max(0, (number(y) - number(v)) / (x - u)))

    def loss(a):
        values = [y - a * x for x, y in landmarks]
        return (max(values) - min(values)) / 2, a, (max(values) + min(values)) / 2

    return min(map(loss, slopes))


def identity_radius(a, b, axis):
    x, y = axis
    return abs((a.cx - b.cx) * x + (a.y - b.y + (a.h - b.h) / 2) * y) / (
        2 * positive(abs(x) + abs(y))
    )


def stage_probability(o, sx, sy):
    if max(o.w, o.h) > 1:
        return 0.0
    nx = NormalDist(0, positive(sx))
    ny = NormalDist(0, positive(sy))
    return (nx.cdf(1 - o.right) - nx.cdf(-o.x)) * (ny.cdf(1 - o.top) - ny.cdf(-o.y))


def support_posterior(scene, chances):
    parents = _parents(scene)
    require(
        len(chances) <= 14
        and chances.keys() <= parents.keys()
        and all(0 <= number(p) <= 1 for p in chances.values())
    )
    result = dict.fromkeys(parents, 0.0)
    order = sorted(scene.objects, key=lambda o: o.y)
    for bits in product((0, 1), repeat=len(chances)):
        present = set(parents) - chances.keys()
        p = 1
        for (k, prob), alive in zip(chances.items(), bits):
            if alive:
                present.add(k)
            p *= prob if alive else 1 - prob
        rooted = {None}
        for o in order:
            if o.id in present and parents[o.id] & rooted:
                rooted.add(o.id)
                result[o.id] += p
    return result


def jitter_spectrum(width, other, start, stop):
    """Left edge uniform over [start,stop], other interval [0,other]."""
    length = positive(stop - start)
    positive(width)
    positive(other)
    atoms = {}
    densities = []
    for a, b in segments(
        [
            start,
            stop,
            *[x for x in (-width, 0, other - width, other) if start < x < stop],
        ]
    ):
        l, r = sorted((_length(a, width, 0, other), _length(b, width, 0, other)))
        if abs(l - r) < 1e-14:
            atoms[l] = atoms.get(l, 0) + (b - a) / length
        else:
            densities.append((l, r, (b - a) / (length * (r - l))))
    return atoms, densities


def consensus_box(observations):
    require(observations)
    cols = list(zip(*(box(o) for o in observations), strict=True))
    return tuple((min(v) + max(v)) / 2 for v in cols), max(
        max(v) - min(v) for v in cols
    ) / 2
