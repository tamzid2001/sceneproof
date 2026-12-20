"""Continuous rectangular stage analysis, clipped to the unit square."""

from collections import defaultdict

from .geometry import box, gaps, index, number, positive, segments
from .scene import supplied_scene


def pixel_scene(name, rows, viewport):
    left, top, w, h = viewport
    positive(w)
    positive(h)
    out = []
    for key, kind, x, y, width, height in rows:
        out.append(
            {
                "id": key,
                "kind": kind,
                "x": (number(x) - number(left)) / w,
                "y": 1 - (number(y) + positive(height) - number(top)) / h,
                "w": positive(width) / w,
                "h": height / h,
            }
        )
    return supplied_scene({"id": name, "objects": out})


def _axes(*scenes):
    objects = [o for s in scenes for o in index(s).values()]

    def axis(i):
        return list(
            segments(
                [0.0, 1.0, *[v for o in objects for v in box(o)[i::2] if 0 < v < 1]]
            )
        )

    return axis(0), axis(1)


def _grid(scene, xs, ys):
    cells = {}
    for i, (x, r) in enumerate(xs):
        active = [o for o in scene.objects if o.x < r and o.right > x]
        for j, (y, t) in enumerate(ys):
            cells[i, j] = tuple(sorted(o.id for o in active if o.y < t and o.top > y))
    return cells


def occupancy_cells(scene):
    xs, ys = _axes(scene)
    return {
        (xs[i][0], ys[j][0], xs[i][1], ys[j][1]): owners
        for (i, j), owners in _grid(scene, xs, ys).items()
    }


def coverage_area(scene):
    result = defaultdict(float)
    for (x, y, r, t), owners in occupancy_cells(scene).items():
        result[len(owners)] += (r - x) * (t - y)
    return dict(result)


def exposed_faces(scene):
    xs, ys = _axes(scene)
    grid = _grid(scene, xs, ys)
    out = []
    for (i, j), owners in grid.items():
        if not owners:
            continue
        x, r = xs[i]
        y, t = ys[j]
        for neighbor, segment in [
            ((i - 1, j), (x, t, x, y)),
            ((i + 1, j), (r, y, r, t)),
            ((i, j - 1), (x, y, r, y)),
            ((i, j + 1), (r, t, x, t)),
        ]:
            if not grid.get(neighbor):
                out.append(segment)
    return out


def sealed_voids(scene):
    xs, ys = _axes(scene)
    cells = _grid(scene, xs, ys)
    unseen = {p for p, v in cells.items() if not v}
    out = []
    while unseen:
        todo = [min(unseen)]
        exterior = False
        boundary = set()
        area = 0
        while todo:
            i, j = todo.pop()
            if (i, j) not in unseen:
                continue
            unseen.remove((i, j))
            area += (xs[i][1] - xs[i][0]) * (ys[j][1] - ys[j][0])
            for neighbor in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                if neighbor not in cells:
                    exterior = True
                elif cells[neighbor]:
                    boundary.update(cells[neighbor])
                elif neighbor in unseen:
                    todo.append(neighbor)
        if not exterior:
            out.append((area, sorted(boundary)))
    return out


def max_bay(scene):
    xs, _ = _axes(scene)
    best = 0, None
    for i, (x, _) in enumerate(xs):
        for _, r in xs[i:]:
            busy = [(o.y, o.top) for o in scene.objects if o.x < r and o.right > x]
            for y, t in gaps(0, 1, busy):
                size = (r - x) * (t - y)
                if size > best[0]:
                    best = size, (x, y, r, t)
    return best


def guillotine(scene):
    def split(items):
        if len(items) < 2:
            return {"leaf": sorted(o.id for o in items)}
        for axis in (0, 1):
            ordered = sorted(items, key=lambda o: box(o)[axis])
            hi = box(ordered[0])[axis + 2]
            for i, o in enumerate(ordered[1:], 1):
                if hi <= box(o)[axis]:
                    return {
                        "axis": "xy"[axis],
                        "cut": hi,
                        "children": [split(ordered[:i]), split(ordered[i:])],
                    }
                hi = max(hi, box(o)[axis + 2])
        return {"inseparable": sorted(o.id for o in items)}

    return split(list(index(scene).values()))


def skyline(scene):
    xs, _ = _axes(scene)
    out = []
    for x, r in xs:
        active = [
            o
            for o in scene.objects
            if o.x < r and o.right > x and o.top > 0 and o.y < 1
        ]
        height = max((min(1, o.top) for o in active), default=0)
        top = tuple(sorted(o.id for o in active if o.top >= height))
        if out and out[-1][2:] == (height, top):
            out[-1] = (out[-1][0], r, height, top)
        else:
            out.append((x, r, height, top))
    return out


def section_moments(scene):
    area = mx = my = xx = yy = xy = 0.0
    for (x, y, r, t), ids in occupancy_cells(scene).items():
        if not ids:
            continue
        a = (r - x) * (t - y)
        u, v = (x + r) / 2, (y + t) / 2
        area += a
        mx += a * u
        my += a * v
        xx += a * (u * u + (r - x) ** 2 / 12)
        yy += a * (v * v + (t - y) ** 2 / 12)
        xy += a * u * v
    if not area:
        return None
    return (mx / area, my / area), (
        xx - mx * mx / area,
        yy - my * my / area,
        xy - mx * my / area,
    )


def partition_match(first, second):
    xs, ys = _axes(first, second)

    def labels(s):
        kinds = index(s)
        return {
            p: tuple(sorted(kinds[k].kind for k in ids))
            for p, ids in _grid(s, xs, ys).items()
        }

    a, b = labels(first), labels(second)
    out = defaultdict(float)
    for i, j in a:
        out[a[i, j], b[i, j]] += (xs[i][1] - xs[i][0]) * (ys[j][1] - ys[j][0])
    return dict(out)
