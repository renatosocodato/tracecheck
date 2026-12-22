"""Reproduce the two exploratory diagnostics using only the standard library."""
from collections import Counter
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "pairs"
panels = json.loads((root / "panels.json").read_text())
methods = json.loads((root / "scores.json").read_text())["methods"]


def shortcut(trace, mode, claim):
    # Same decision as test_posthoc_shortcut in pairs/test_pairs.py
    t, x = trace["time"], trace["signal"]
    a, b = trace["band"]
    inside = [i for i, v in enumerate(x) if a <= v <= b]
    i, j = inside[0], inside[-1]
    assert i > 0 and inside == list(range(i, j + 1))
    exits = j < len(t) - 1
    extends = a < x[i] < b or (exits and a < x[j] < b)
    low = {"span": True, "hold": not exits, "linear": not extends}[mode]
    return low == (claim == t[j] - t[i])


def probe():
    errors = Counter()
    seen = 0
    for p in panels:
        lo, hi = sorted(set(p["durations"]))
        assert lo + 1 < hi
        for mode, value in zip(("hold", "span", "linear"), p["durations"], strict=True):
            for claim in (lo, hi):
                assert shortcut(p["trace"], mode, claim) == (claim == value)
                seen += 1
            if shortcut(p["trace"], mode, lo + 1):
                errors[mode] += 1
    print("Original unique checks", seen, "Third-value false accepts", dict(errors),
          "total", sum(errors.values()), "/", 3 * len(panels))


def paired(menu):
    key = "large" + menu
    delta = [y - x for x, y in zip(methods[key]["family"],
                                    methods[key + "_exact"]["family"], strict=True)]
    assert len(delta) == 16 and sum(delta) == methods[key + "_exact"]["pairs"] - methods[key]["pairs"]
    # Exact empirical bootstrap distribution of the paired total over 16 families.
    dist = Counter({0: 1})
    for _ in delta:
        nxt = Counter()
        for total, n in dist.items():
            for d in delta:
                nxt[total + d] += n
        dist = nxt
    assert sum(dist.values()) == 16**16

    def percentile(k):
        count = 0
        for total, n in sorted(dist.items()):
            count += n
            if 1000 * count >= k * 16**16:
                return round(100 * total / 96, 2)

    loo = [(sum(delta) - d) * 100 / 90 for d in delta]
    print(menu, delta, "gain (pp)", round(sum(delta)*100/96, 2),
          "95%", percentile(25), percentile(975), "LOO", round(min(loo), 2), round(max(loo), 2))


if __name__ == "__main__":
    probe()
    for menu in "AB":
        paired(menu)
