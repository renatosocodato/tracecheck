"""SIEVE 2 x 2. Run with Python 3.12 on Unix."""
import argparse
import csv
import importlib.util
import resource
import sys
import time
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
METHODS = ("IL", "IS", "DL", "DS")
SCENARIOS = ("static", "stream")
ORDERS = ("original", "ascending", "descending")
CLOCKS = ("cpu", "wall")
REPS = range(5)


def prior(root):
    path = root / "portfolio/round2/SIEVE/run.py"
    spec = importlib.util.spec_from_file_location("sieve2", path)
    src = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    return src, src.load(root)


class Ordered:
    def __init__(self, values):
        self.values, self.ids = zip(*sorted(values))

    def above(self, tau):
        return set(self.ids[bisect_right(self.values, tau):])


class Index:
    def __init__(self, method, data, state):
        self.lazy = method[0] == "D"
        self.sorted = method[1] == "S"
        self.data = data
        self.state = state
        self.states = {}

    def extend(self, full):
        fresh = not self.states
        if fresh:
            self.states = {k: self.state(self.lazy) for k in self.data}
        for k, (y, gaps, cut) in self.data.items():
            self.states[k].append(y, gaps, 1 if fresh else cut, len(y) if full else cut)
        if self.lazy:
            if self.sorted:
                self.low = Ordered((s.low, k) for k, s in self.states.items())
                self.high = Ordered((s.high, k) for k, s in self.states.items())
        else:
            values = ((s.exact(), k) for k, s in self.states.items())
            if self.sorted:
                self.index = Ordered(values)
            else:
                self.values = [(d, k) for d, k in values]

    def query(self, tau):
        if not self.lazy:
            if self.sorted:
                return self.index.above(tau)
            return {k for d, k in self.values if d > tau}
        if not self.sorted:
            return {k for k, s in self.states.items() if s.above(tau)}
        accepted = self.low.above(tau)
        uncertain = self.high.above(tau) - accepted
        accepted.update(k for k in uncertain if self.states[k].exact() > tau)
        return accepted


def events(scenario, order, taus):
    yield "build", None
    if scenario == "stream":
        yield "prefix", 4
        yield "update", None
    seq = taus if order == "original" else sorted(taus, reverse=order == "descending")
    for j, t in enumerate(seq, 1):
        yield str(j), t


def prepare(root):
    src, first = prior(root)
    assert len(set(src.TAUS)) == 30
    data = {}
    controls = {}
    for key, c, _, y, dt, _, _ in first.cases():
        if c == "fixed":
            controls[key] = (y, dt, max(2, len(y)-1))
        else:
            data[key] = (y, dt, len(y)-round(len(y)/10))
    assert len(controls) == 60 and len(data) == 1200
    check_refs = {full: src.oracle(first, controls, full) for full in (False, True)}
    for method in METHODS:
        engine = Index(method, controls, src.State)
        for full in (False, True):
            engine.extend(full)
            for tau, (expected, _) in check_refs[full].items():
                assert engine.query(tau) == expected
                assert engine.query(tau) == expected
    refs = {full: src.oracle(first, data, full) for full in (False, True)}
    with (first.ROOT / "cases.csv").open() as f:
        ids = {r["case_id"] for r in csv.DictReader(f) if r["cadence"] != "fixed"
               and r["tau"] == "4" and r["truth"] == "1"}
    assert ids == refs[True][4][0] and len(ids) == 338
    return src, data, refs


def schedule():
    for rep in REPS:
        for i, (scenario, order) in enumerate(product(SCENARIOS, ORDERS)):
            j = (rep+i) % 4
            for pos, method in enumerate(METHODS[j:] + METHODS[:j]):
                yield scenario, order, rep, pos, method


def trial(src, data, refs, scenario, order, rep, pos, method):
    engine = Index(method, data, src.State)
    full = scenario == "static"
    cpu = wall = 0
    for event, tau in events(scenario, order, src.TAUS):
        full = full or event == "update"
        start = time.perf_counter_ns()
        before = time.process_time_ns()
        if tau is None:
            engine.extend(full)
        else:
            result = engine.query(tau)
        c = time.process_time_ns() - before
        w = time.perf_counter_ns() - start
        cpu += c
        wall += w
        hits = ties = ""
        if tau is not None:
            expected, ties = refs[full][tau]
            assert result == expected, (method, event, result ^ expected)
            hits = len(result)
            del result
        yield dict(scenario=scenario, order=order, rep=rep, position=pos, method=method,
                   event=event, tau="" if tau is None else str(tau), hits=hits, ties=ties,
                   cpu_ns=c, wall_ns=w, cum_cpu_ns=cpu, cum_wall_ns=wall)


def measure(root, path):
    if path.exists():
        raise FileExistsError(path)
    setup = prepare(root)
    rows = [r for key in schedule() for r in trial(*setup, *key)]
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify(root, rows):
    src, data, refs = prepare(root)
    it = iter(rows)
    for key in schedule():
        scenario, order, rep, pos, method = key
        totals = dict(cpu_ns=0, wall_ns=0)
        full = scenario == "static"
        if rep == 0:
            replay = trial(src, data, refs, *key)
        for event, tau in events(scenario, order, src.TAUS):
            row = next(it)
            assert (row["scenario"], row["order"], int(row["rep"]),
                    int(row["position"]), row["method"]) == key
            assert row["event"] == event
            full = full or event == "update"
            if tau is None:
                assert row["tau"] == row["hits"] == row["ties"] == ""
            else:
                expected, ties = refs[full][tau]
                assert Fraction(row["tau"]) == tau
                assert (int(row["hits"]), int(row["ties"])) == (len(expected), ties)
            for field in totals:
                assert int(row[field]) >= 0
                totals[field] += int(row[field])
                assert totals[field] == int(row["cum_"+field])
            if rep == 0:
                actual = next(replay)
                assert all(row[k] == str(v) for k, v in actual.items() if not k.endswith("_ns"))
    assert next(it, None) is None
    print("Verified schedules, totals, IDs, ties, updates and independent controls")


def contrasts(rows):
    groups = defaultdict(dict)
    for r in rows:
        if not r["event"].isdigit():
            continue
        for clock in CLOCKS:
            key = r["scenario"], r["order"], int(r["event"]), clock, int(r["rep"])
            groups[key][r["method"]] = int(r["cum_"+clock+"_ns"])
    assert len(groups) == 2*3*30*2*5
    for (scenario, order, q, clock, rep), costs in sorted(groups.items()):
        il, iso, dl, ds = (costs[m] for m in METHODS)
        yield dict(scenario=scenario, order=order, q=q, clock=clock, rep=rep,
                   IL=il, IS=iso, DL=dl, DS=ds, sort_I=il-iso, sort_D=dl-ds,
                   defer_L=dl-il, defer_S=ds-iso, interaction=(il-iso)-(dl-ds))


def report(rows):
    print("scenario order q clock | IL IS DL DS sort_I sort_D defer_L defer_S interaction [min max] ms")
    groups = defaultdict(list)
    for r in contrasts(rows):
        groups[r["scenario"], r["order"], r["q"], r["clock"]].append(r)
    for key, group in groups.items():
        if key[2] not in (1, 30):
            continue
        estimates = [median(r[k] for r in group) for k in list(group[0])[5:]]
        values = [r["interaction"] for r in group]
        print(*key, *(round(v/1e6, 3) for v in (*estimates, min(values), max(values))))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Tests require assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--measure", type=Path)
    parser.add_argument("--archive", type=Path, default=HERE/"timing.csv")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--contrasts", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.measure:
        soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
        limits = [v for v in (150, soft, hard) if v >= 0]
        resource.setrlimit(resource.RLIMIT_CPU, (min(limits), hard))
        start = time.perf_counter()
        measure(root, args.measure)
        print(sys.version.split()[0], "wall", time.perf_counter()-start,
              "cpu", time.process_time(), "maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    with (args.measure or args.archive).open() as f:
        rows = list(csv.DictReader(f))
    if args.check:
        verify(root, rows)
    if args.contrasts:
        results = list(contrasts(rows))
        with args.contrasts.open("x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=results[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(results)
    report(rows)
