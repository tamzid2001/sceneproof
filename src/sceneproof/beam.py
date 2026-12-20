"""Dimensionally consistent idealized statics demonstrations. Never a load rating."""

from math import hypot, inf

from .geometry import number, positive, require


def two_bearings(a, b, loads):
    span = positive(number(b) - number(a))
    right = sum((number(x) - a) * number(f) for x, f in loads) / span
    return sum(f for _, f in loads) - right, right


def beam_diagram(a, b, loads):
    l, r = two_bearings(a, b, loads)
    changes = {a: l, b: r}
    for x, f in loads:
        changes[x] = changes.get(x, 0) - f
    shear = moment = 0
    prev = min(changes)
    points = []
    for x in sorted(changes):
        moment += shear * (x - prev)
        shear += changes[x]
        points.append((x, shear, moment))
        prev = x
    return points, max(points, key=lambda row: abs(row[2]))


def elastic_profile(span, rigidity, loads, probes):
    positive(span)
    positive(rigidity)
    require(all(0 <= number(a) <= span and number(p) == p for a, p in loads))

    def contribution(a, p, x):
        u, v = (x, span - a) if x <= a else (span - x, a)
        return p * u * v * (span**2 - u * u - v * v) / (6 * span * rigidity)

    require(all(0 <= number(x) <= span for x in probes))
    return [sum(contribution(a, p, x) for a, p in loads) for x in probes]


def pressure_patch(width, force, at):
    positive(width)
    positive(force)
    require(0 < number(at) < width)
    if at < width / 3:
        return 0, 3 * at, 2 * force / (3 * at), 0
    if at > 2 * width / 3:
        length = 3 * (width - at)
        return width - length, width, 0, 2 * force / length
    avg = force / width
    tilt = 6 * (at / width - 0.5)
    return 0, width, max(0, avg * (1 - tilt)), max(0, avg * (1 + tilt))


def pad_fit(pads, load):
    require(pads)
    positive(load)
    full = k = 0
    for gap, stiff in sorted(pads):
        require(number(gap) >= 0)
        if k and (load + full) / k <= gap:
            break
        k += positive(stiff)
        full += gap * stiff
    depth = (load + full) / k
    return depth, [max(0, depth - number(g)) * positive(s) for g, s in pads]


def tip_payload(a, b, loads, x):
    left, right = two_bearings(a, b, loads)
    require(min(left, right) >= 0)
    effects = two_bearings(a, b, [(x, 1)])
    return min((v / -e for v, e in zip((left, right), effects) if e < 0), default=inf)


def hanger_split(left, right, hook, weight):
    positive(weight)
    u, v = (number(x) - number(y) for x, y in zip(left, hook, strict=True))
    r, s = (number(x) - number(y) for x, y in zip(right, hook, strict=True))
    require(u < 0 < r and min(v, s) > 0)
    d = v * r - u * s
    return weight * r * hypot(u, v) / d, -weight * u * hypot(r, s) / d


def jack_height(span, rigidity, loads, at, target, unloaded_gap):
    require(0 < at < span)
    sag = elastic_profile(span, rigidity, loads, [at])[0]
    compliance = elastic_profile(span, rigidity, [(at, 1)], [at])[0]
    require(0 <= number(target) <= min(sag, number(unloaded_gap)))
    return (sag - target) / compliance, unloaded_gap - target


def reaction_inverse(span, left, right):
    positive(span)
    for a, b in [left, right]:
        require(0 <= number(a) <= number(b))
    lo, hi = left
    a, b = right
    require(hi + b > 0)
    return (span * a / (a + hi) if hi else span, span * b / (lo + b) if b else 0)


def cantilever_stock(span, load, modulus, stress, deflection, stock):
    for v in [span, load, modulus, stress, deflection]:
        positive(v)
    choices = []
    for w, h in stock:
        positive(w)
        positive(h)
        if (
            6 * load * span / (w * h * h) <= stress
            and 4 * load * span**3 / (modulus * w * h**3) <= deflection
        ):
            choices.append((w * h, w, h))
    return min(choices)[1:] if choices else None
