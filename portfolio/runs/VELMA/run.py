"""VELMA development only. Python 3.12, standard library."""
from collections import defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
MODES = ("hold", "span", "linear")


def features(trace):
    t, x = trace["time"], trace["signal"]
    a, b = trace["band"]
    assert len(t) == len(x) and all(u < v for u, v in zip(t, t[1:]))
    indices = [i for i, y in enumerate(x) if a <= y <= b]
    i, j = indices[0], indices[-1]
    assert i > 0 and indices == list(range(i, j + 1))
    gap = t[j+1] - t[j] if j+1 < len(t) else 0
    extends = a < x[i] < b or (gap > 0 and a < x[j] < b)
    return t[j] - t[i], gap, extends


def hold(trace):
    t, x = trace["time"], trace["signal"]
    a, b = trace["band"]
    total = sum(v-u for u, v, y in zip(t, t[1:], x) if a <= y <= b)
    # Independent check by occupation of each integer second.
    occupied = set()
    for i in range(len(x)-1):
        if a <= x[i] <= b:
            occupied.update(range(t[i], t[i+1]))
    assert total == len(occupied)
    return total


def decisions(trace, mode, claim):
    span, gap, extends = features(trace)
    low = {"hold": gap == 0, "span": True, "linear": not extends}[mode]
    result = {"shortcut": low == (claim == span), "accept_all": True}
    if mode == "hold":
        # Compare categories only. No access to sister, other claim or reference.
        result["bucket"] = min(gap, 2) == min(claim-span, 2)
        result["reject_plus_one"] = result["shortcut"] and claim != span+1
        result["exact"] = claim == hold(trace)
    return result


def sisters(n):
    # 32 constructed families, balanced across four long exit gaps.
    span = 10 + (13*n) % 32
    entry = 3 + n % 11
    end = entry + span
    k = 2 + n % 4
    a = 8 + n % 7
    side = -1 if n % 2 else 1
    for gap in ((1, k) if n % 8 < 4 else (k, 1)):
        trace = dict(time=[0, entry, entry+span//3, end, end+gap, 80],
                     signal=[a+2-4*side, a+2-2*side, a+2, a+2+2*side,
                             a+2+4*side, a+2+5*side], band=[a, a+4], unit="s")
        assert features(trace) == (span, gap, False)
        assert hold(trace) == span+gap
        yield trace, span, k


def build():
    traces, cases = {}, []

    def add(panel, family, key, trace, mode, claims, truth):
        traces[key] = trace
        for claim in claims:
            cases.append(dict(panel=panel, family=family, series=key, rule=mode,
                              claim_s=claim, truth_s=truth, label=claim == truth,
                              decisions=decisions(trace, mode, claim)))

    original = json.loads((HERE / "original.json").read_text())
    assert len(original) == 16
    for p in original:
        key, trace = p["id"], p["trace"]
        lo, hi = sorted(set(p["durations"]))
        assert lo+1 < hi and hold(trace) == p["durations"][0]
        for mode, value in zip(MODES, p["durations"], strict=True):
            add("original", key, key, trace, mode, [lo, hi], value)
            add("original_probe", key, key, trace, mode, [lo+1], value)

    for n in range(32):
        family = f"D{n+1:02d}"
        twins = list(sisters(n))
        first, second = [item[0] for item in twins]
        assert first["signal"] == second["signal"]
        assert [i for i, (x, y) in enumerate(zip(first["time"], second["time"]))
                if x != y] == [4]
        for letter, (trace, span, k) in zip("AB", twins, strict=True):
            key = family + letter
            truth = hold(trace)
            claims = [span+1, span+k]
            if n % 4 in (1, 2):
                claims.reverse()
            add("inversion", family, key, trace, "hold", claims, truth)
            add("extra_false", family, key, trace, "hold", [span+k+1], truth)
    return traces, cases


def score(cases):
    groups = defaultdict(list)
    for row in cases:
        for method, answer in row["decisions"].items():
            groups[row["panel"], row["rule"], method].append(
                (row["series"], row["family"], row["label"], answer))
    summary = {}
    for (panel, mode, method), rows in sorted(groups.items()):
        by_series, by_family = defaultdict(list), defaultdict(list)
        for series, family, gold, answer in rows:
            by_series[series].append(gold == answer)
            by_family[family].append(gold == answer)
        stats = dict(n=len(rows), correct=sum(g == a for _, _, g, a in rows),
                     false_accept=sum(a and not g for _, _, g, a in rows),
                     false_reject=sum(g and not a for _, _, g, a in rows))
        if panel in ("original", "inversion"):
            assert all(len(v) == 2 for v in by_series.values())
            stats.update(pairs=sum(map(all, by_series.values())),
                         families=sum(map(all, by_family.values())))
        summary.setdefault(panel, {}).setdefault(mode, {})[method] = stats
    return summary


def test(cases, summary):
    assert len(cases) == 336
    assert summary == score(reversed(cases))
    for mode, errors in zip(MODES, [11, 0, 11], strict=True):
        assert summary["original"][mode]["shortcut"]["correct"] == 32
        assert summary["original_probe"][mode]["shortcut"]["false_accept"] == errors
    labels = defaultdict(list)
    for row in cases:
        if row["panel"] == "inversion":
            labels[row["family"], row["claim_s"]].append(row["label"])
        if row["panel"].endswith("probe") or row["panel"] == "extra_false":
            assert not row["label"]
    assert len(labels) == 64 and all(sorted(v) == [False, True] for v in labels.values())
    assert summary["inversion"]["hold"]["exact"]["families"] == 32
    # Positive control for pair scoring, separate from experimental rows.
    mock = [dict(panel="inversion", rule="hold", family=i, series=i,
                 label=y, decisions={"control": y != (i < 5 and y)})
            for i in range(100) for y in (True, False)]
    assert score(mock)["inversion"]["hold"]["control"]["pairs"] == 95


if __name__ == "__main__":
    traces, cases = build()
    summary = score(cases)
    test(cases, summary)
    for name, data in [("cases", dict(traces=traces, cases=cases)), ("summary", summary)]:
        (HERE / f"{name}.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(json.dumps({p: s["hold"] for p, s in summary.items()}, sort_keys=True))
