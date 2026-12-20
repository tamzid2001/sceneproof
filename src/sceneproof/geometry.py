"""Shared operations on normalized stage sections."""

from itertools import pairwise
from math import isfinite

from .models import Scene

TINY = 1e-10


def require(ok, reason="Invalid geometry"):
    if not ok:
        raise ValueError(reason)


def number(x):
    require(type(x) in (int, float) and abs(x) <= 1e12 and isfinite(x))
    return x


def positive(x):
    require(number(x) > 0)
    return x


def index(scene):
    require(isinstance(scene, Scene) and len(scene.objects) <= 64)
    out = {}
    for o in scene.objects:
        require(o.id not in out)
        number(o.x)
        number(o.y)
        positive(o.w)
        positive(o.h)
        out[o.id] = o
    return out


def center(o):
    return o.cx, o.y + o.h / 2


def box(o):
    return o.x, o.y, o.right, o.top


def overlap(a, b):
    x, y = max(a[0], b[0]), max(a[1], b[1])
    r, t = min(a[2], b[2]), min(a[3], b[3])
    return (x, y, r, t) if r > x and t > y else None


def segments(edges):
    return pairwise(sorted(set(edges)))


def envelope(items):
    require(items)
    return (
        min(o.x for o in items),
        min(o.y for o in items),
        max(o.right for o in items),
        max(o.top for o in items),
    )


def gaps(lo, hi, covered):
    out = []
    for a, b in sorted(covered):
        if b <= lo or a >= hi:
            continue
        if a > lo:
            out.append((lo, a))
        lo = max(lo, b)
    if lo < hi:
        out.append((lo, hi))
    return out
