"""SIEVE development only. Python 3.12, standard library."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
LO, HI = 0, 4
TAUS = (4, 0, 2, 8)
CELLS = tuple(product(("regular", "irregular"), ("none", "single", "multiple"), (64, 512)))


def generated(seed, cadence, pattern, n):
    rng = Random(seed)
    visits = {"none": 0, "single": 1, "multiple": rng.randint(2, 6)}[pattern]
    switches = set(rng.sample(range(1, n), 2 * visits))
    inside = False
    values = []
    side = rng.choice((-1, 1))
    for i in range(n):
        if i in switches:
            inside = not inside
            if not inside:
                side = rng.choice((-1, 1))
        if inside:
            values.append(rng.randint(LO, HI))
        else:
            values.append((LO if side < 0 else HI) + side * rng.randint(1, 6))
    gaps = [2 if cadence == "regular" else rng.randint(1, 3) for _ in range(n - 1)]
    return values, gaps, visits


# Exact expected disagreement per unit gap, specified independently.
FIXTURES = {
    "below": ((-1, -1), F(0)),
    "lower": ((0, 0), F(0)),
    "upper": ((4, 4), F(0)),
    "across_inside": ((0, 4), F(0)),
    "jump_up": ((-2, 6), F(1, 2)),
    "jump_down": ((6, -2), F(1, 2)),
    "enter_edge": ((-1, 0), F(0)),
    "exit_edge": ((4, 5), F(1)),
    "singleton": ((-1, 2, 5), F(4, 3)),
    "two_exits": ((0, -1, 4, 5), F(2)),
}


def cases():
    for cell, (cadence, pattern, n) in enumerate(CELLS):
        for j in range(100):
            seed = 17231800 + cell * 100 + j
            y, dt, visits = generated(seed, cadence, pattern, n)
            yield str(seed), cadence, pattern, y, dt, visits, None
    for name, (y, expected) in FIXTURES.items():
        for gap in (1, 2, 3, 4, 5, 8):
            yield f"{name}-{gap}", "fixed", name, y, [gap] * (len(y)-1), None, gap * expected


def reference(y, dt):
    """Split at every crossing and integrate by exact midpoint membership."""
    held = span = 0
    linear = F(0)
    for (a, b), width in zip(pairwise(y), dt, strict=True):
        if LO <= a <= HI:
            held += width
            if LO <= b <= HI:
                span += width
        if a == b:
            linear += width * (LO <= a <= HI)
            continue
        cuts = [F(0), F(1)]
        for edge in (LO, HI):
            u = F(edge - a, b - a)
            if 0 < u < 1:
                cuts.append(u)
        for start, stop in pairwise(sorted(cuts)):
            if LO <= a + (b - a) * (start + stop) / 2 <= HI:
                linear += width * (stop - start)
    return held, span, linear


def bounds(y, dt):
    classes = [(a > HI) - (a < LO) for a in y]
    low = high = 0
    for (a, b), width in zip(pairwise(classes), dt, strict=True):
        if a != b:
            high += width
            if a == 0:
                low += width
    return low, high


def transitions(y, dt):
    """One pass. Intersect the segment's value range with the band."""
    exits = count = 0
    extra = F(0)
    for (a, b), width in zip(pairwise(y), dt, strict=True):
        if (a < LO and b < LO) or (a > HI and b > HI) or (LO <= a <= HI and LO <= b <= HI):
            continue
        count += 1
        if LO <= a <= HI:
            exits += width
        left, right = sorted((a, b))
        extra += F(width * (min(right, HI) - max(left, LO)), right - left)
    return max(exits, extra), count


def check(ok, where):
    if not ok:
        raise AssertionError(where)


def main():
    rows = []
    groups = defaultdict(Counter)
    seen = set()
    for key, cadence, pattern, y, dt, visits, expected in cases():
        check(len(y) >= 2 and min(dt) > 0, key)
        if visits is not None:
            signature = tuple(y), tuple(dt)
            check(signature not in seen, key)
            seen.add(signature)
            runs = sum(LO <= a <= HI and (i == 0 or not LO <= y[i-1] <= HI)
                       for i, a in enumerate(y))
            check(runs == visits, key)
        held, span, linear = reference(y, dt)
        d = max(held, span, linear) - min(held, span, linear)
        low, high = bounds(y, dt)
        rival, count = transitions(y, dt)
        check(low == held - span and low <= d <= high and rival == d, key)
        check(expected is None or d == expected, key)
        for tau in TAUS:
            action = "accept" if low > tau else "exclude" if high <= tau else "refine"
            found = action == "accept" or (action == "refine" and rival > tau)
            truth = d > tau
            check(found == truth, (key, tau))
            rows.append(dict(case_id=key, cadence=cadence, pattern=pattern, n=len(y),
                             visits=visits, tau=tau, held=held, span=span, linear=linear,
                             D=d, L=low, U=high, rival=rival, transitions=count,
                             action=action, truth=int(truth), found=int(found)))
            group = (cadence, pattern, len(y)) if visits is not None else ("fixed", "all", 0)
            g = groups[tau, *group]
            g[action] += 1
            g.update(positive=int(truth), equality=int(d == tau), transitions=count,
                     refined_transitions=count if action == "refine" else 0)
    check(len(seen) == 1200 and len(rows) == 1260 * len(TAUS), "sample")
    summary = []
    for (tau, cadence, pattern, n), g in groups.items():
        total = g["accept"] + g["exclude"] + g["refine"]
        check(total == (60 if cadence == "fixed" else 100), "cell")
        summary.append(dict(tau=tau, cadence=cadence, pattern=pattern, n=n or "",
                            total=total, accept=g["accept"], exclude=g["exclude"],
                            refine=g["refine"], resolved=(total-g["refine"])/total,
                            positive=g["positive"], equality=g["equality"],
                            transitions=g["transitions"], refined_transitions=g["refined_transitions"]))
    for filename, data in (("cases.csv", rows), ("summary.csv", summary)):
        with (ROOT / filename).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    print(f"{len(seen)} generated + 60 fixed, {len(rows)} decisions, all checks passed")


if __name__ == "__main__":
    main()
