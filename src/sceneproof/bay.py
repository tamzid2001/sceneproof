"""Shelf arithmetic and bounded placement subproblems. No changes to a scene."""

import itertools
from functools import lru_cache
from math import ceil

from .geometry import TINY, gaps, number, positive, require


def free_rails(scene, key, height):
    o = scene.get(key)
    positive(height)
    if o.top + height > 1 + TINY:
        return []
    return gaps(
        max(0, o.x),
        min(1, o.right),
        [
            (p.x, p.right)
            for p in scene.objects
            if p.id != key and p.y < o.top + height - TINY and p.top > o.top + TINY
        ],
    )


def rack_pitch(rows, pitch, board):
    positive(pitch)
    require(number(board) >= 0)
    level = 0
    out = []
    for height in rows:
        out.append(level * pitch)
        level += ceil((positive(height) + board) / pitch - TINY)
    return out, level * pitch


def divider_cuts(span, groups, holes):
    require(
        1 <= len(groups) <= 64
        and len(holes) <= 128
        and all(0 <= a < b <= span for a, b in groups)
    )
    target = positive(span) / len(groups)
    states = {0: (0, [])}
    for (_, r), (l, _) in itertools.pairwise(groups):
        states = {
            x: min(
                (cost + (x - y - target) ** 2, path + [x])
                for y, (cost, path) in states.items()
            )
            for x in holes
            if r <= x <= l
        }
        if not states:
            return None
    return min(
        (cost + (span - y - target) ** 2, path) for y, (cost, path) in states.items()
    )[1]


def pallet_fill(width, height, w, h):
    require(all(type(x) is int and 0 < x <= 100000 for x in (width, height, w, h)))
    return max(
        (
            i * (width // w) + ((height - i * h) // w) * (width // h),
            i,
            (height - i * h) // w,
        )
        for i in range(height // h + 1)
    )


def lift_chain(scene, key):
    o = scene.get(key)
    free = gaps(
        0,
        1,
        [(p.x, p.right) for p in scene.objects if p.id != key and p.top > o.y + TINY],
    )
    return [(a, b - o.w) for a, b in free if b - a >= o.w]


def exchange_buffer(cycles, bays):
    """A cycle holds its temporary bay over [begin,end). Fits a chosen pivot."""
    require(len(cycles) <= 13 and len(bays) <= 10)
    busy = [-1] * len(bays)
    ordered = sorted(enumerate(cycles), key=lambda p: p[1][0])
    chosen = [None] * len(cycles)
    calls = 0

    def assign(i):
        nonlocal calls
        calls += 1
        require(calls <= 100000, "exchange search budget")
        if i == len(ordered):
            return tuple(chosen)
        k, (start, end, pivots) = ordered[i]
        require(0 <= start < end and pivots)
        for b, capacity in enumerate(bays):
            if start < busy[b]:
                continue
            pivot = next(
                (j for j, w in enumerate(pivots) if positive(w) <= positive(capacity)),
                None,
            )
            if pivot is None:
                continue
            old = busy[b]
            busy[b] = end
            chosen[k] = (b, pivot)
            result = assign(i + 1)
            if result is not None:
                return result
            busy[b] = old
        return None

    return assign(0)


def shelf_merge(first, second, widths, spacing):
    require(len(first) + len(second) <= 128)

    @lru_cache(None)
    def solve(i, j, prior):
        options = []
        for seq, pos, a, b in [(first, i, i + 1, j), (second, j, i, j + 1)]:
            if pos >= len(seq):
                continue
            k = seq[pos]
            gap = 0 if prior is None else number(spacing.get((prior, k), 0))
            require(gap >= 0 and k is not None)
            value, order = solve(a, b, k)
            options.append((positive(widths[k]) + gap + value, (k, *order)))
        return min(options, key=lambda p: p[0], default=(0, ()))

    return solve(0, 0, None)


def cut_list(stock, pieces, kerf):
    require(
        len(pieces) <= 16
        and number(kerf) >= 0
        and all(0 < positive(v) <= stock for v in pieces)
    )
    # At equal subset size, fewer rails then least tail usage dominates.
    best = {0: (0, 0, ())}
    for mask in range(1, 1 << len(pieces)):
        options = []
        for i, w in enumerate(pieces):
            if not mask & (1 << i):
                continue
            n, last, order = best[mask ^ (1 << i)]
            if n and last + kerf + w <= stock:
                options.append((n, last + kerf + w, (*order, (n, i))))
            else:
                options.append((n + 1, w, (*order, (n + 1, i))))
        best[mask] = min(options)
    n, _, cuts = best[(1 << len(pieces)) - 1]
    return n, cuts


def support_spacing(length, holes, reach, span):
    require(
        positive(length) > 0
        and 0 <= number(reach) <= length
        and positive(span) > 0
        and all(0 <= x <= length for x in holes)
    )
    out = []
    limit = reach
    while not out or out[-1] < length - reach:
        next_hole = max(
            (x for x in holes if x <= limit and (not out or x > out[-1])), default=None
        )
        if next_hole is None:
            return None
        out.append(next_hole)
        limit = next_hole + span
    return out


def retrieval_cost(demand, effort):
    require(
        demand.keys() == effort.keys() and all(number(x) >= 0 for x in demand.values())
    )
    order = sorted(demand, key=lambda x: -demand[x] / positive(effort[x]))
    cost = prior = 0
    for key in order:
        cost += demand[key] * prior
        prior += effort[key]
    return order, cost
