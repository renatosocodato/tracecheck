"""Reproduce SIEVE round 2 with Python 3.12. Timings are never overwritten."""
import argparse
import csv
import importlib.util
import resource
import sys
import time
from bisect import bisect_right
from fractions import Fraction as F
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
TAUS = (4, 0, 2, 8) + tuple(F(i, 2) for i in range(30) if i not in (0, 4, 8, 16))
METHODS = ("direct", "sorted", "bounds")
REPS = range(5)


def load(root):
    path = root / "portfolio/runs/SIEVE/run.py"
    spec = importlib.util.spec_from_file_location("first_round", path)
    src = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def overlap(a, b, dt):
    if b < a:
        a, b = b, a
    return F(dt * (min(b, 4) - max(a, 0)), b - a)


class State:
    """Additive exit time and linear excess. Lazy states retain pending crossings."""
    __slots__ = ("low", "high", "extra", "pending")

    def __init__(self, lazy):
        self.low = self.high = self.extra = 0
        self.pending = [] if lazy else None

    def append(self, y, gaps, start, stop):
        a = y[start - 1]
        previous = (a > 4) - (a < 0)
        for i in range(start, stop):
            b = y[i]
            current = (b > 4) - (b < 0)
            if previous != current:
                dt = gaps[i-1]
                if previous == 0:
                    self.low += dt
                if self.pending is None:
                    self.extra += overlap(a, b, dt)
                else:
                    self.high += dt
                    self.pending.append((a, b, dt))
            previous, a = current, b

    def exact(self):
        if self.pending:
            for segment in self.pending:
                self.extra += overlap(*segment)
            self.pending.clear()
        return max(self.low, self.extra)

    def above(self, tau):
        if self.low > tau:
            return True
        if self.high <= tau:
            return False
        return self.exact() > tau


class Search:
    def __init__(self, method, data):
        self.method = method
        self.data = data
        self.states = {}
        self.full = False

    def extend(self, full):
        self.full = full
        if self.method == "direct":
            return
        if not self.states:
            self.states = {k: State(self.method == "bounds") for k in self.data}
            fresh = True
        else:
            fresh = False
        for k, (y, gaps, cut) in self.data.items():
            self.states[k].append(y, gaps, 1 if fresh else cut, len(y) if full else cut)
        if self.method == "sorted":
            pairs = sorted((s.exact(), k) for k, s in self.states.items())
            self.values, self.ids = zip(*pairs)

    def query(self, tau):
        if self.method == "sorted":
            return set(self.ids[bisect_right(self.values, tau):])
        if self.method == "bounds":
            return {k for k, s in self.states.items() if s.above(tau)}
        result = set()
        for k, (y, gaps, cut) in self.data.items():
            s = State(False)
            s.append(y, gaps, 1, len(y) if self.full else cut)
            if s.exact() > tau:
                result.add(k)
        return result


def oracle(src, data, full):
    ds = {}
    for k, (y, gaps, cut) in data.items():
        end = len(y) if full else cut
        durations = src.reference(y[:end], gaps[:end-1])
        ds[k] = max(durations) - min(durations)
    return {t: ({k for k, d in ds.items() if d > t}, sum(d == t for d in ds.values()))
            for t in TAUS}


def test(src):
    fixtures = {k: (y, gaps, max(2, len(y)-1))
                for k, c, _, y, gaps, _, _ in src.cases() if c == "fixed"}
    assert len(fixtures) == 60 and len(set(TAUS)) == 30
    for method in METHODS:
        engine = Search(method, fixtures)
        for full in (False, True):
            engine.extend(full)
            for tau, (expected, _) in oracle(src, fixtures, full).items():
                assert engine.query(tau) == expected
                assert engine.query(tau) == expected


def trial(data, refs, scenario, rep, position, method):
    engine = Search(method, data)
    cpu = wall = 0
    full = scenario == "static"
    for event in (["build"] if full else ["build", "prefix", "update"]) + list(range(1, 31)):
        tau = TAUS[event-1] if isinstance(event, int) else 4 if event == "prefix" else None
        if event == "update":
            full = True
        before = time.perf_counter_ns()
        start = time.process_time_ns()
        if tau is None:
            engine.extend(full)
        else:
            ids = engine.query(tau)
        c = time.process_time_ns() - start
        w = time.perf_counter_ns() - before
        cpu += c
        wall += w
        hits = ties = ""
        if tau is not None:
            expected, ties = refs[full][tau]
            assert ids == expected, (method, event, ids ^ expected)
            hits = len(ids)
            del ids
        pending = (sum(len(s.pending) for s in engine.states.values())
                   if method == "bounds" else "")
        yield dict(scenario=scenario, rep=rep, position=position, method=method,
                   event=event, tau=tau, hits=hits, ties=ties, pending=pending,
                   cpu_ns=c, wall_ns=w, cum_cpu_ns=cpu, cum_wall_ns=wall)


def prepare(src):
    test(src)
    data = {k: (y, gaps, len(y) - round(len(y)/10))
            for k, c, _, y, gaps, _, _ in src.cases() if c != "fixed"}
    assert len(data) == 1200
    refs = {full: oracle(src, data, full) for full in (False, True)}
    with (src.ROOT / "cases.csv").open() as f:
        first = {r["case_id"] for r in csv.DictReader(f)
                 if r["cadence"] != "fixed" and r["tau"] == "4" and r["truth"] == "1"}
    assert first == refs[True][4][0] and len(first) == 338
    return data, refs


def verify(src, path):
    data, refs = prepare(src)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for scenario in ("static", "stream"):
        for method in METHODS:
            engine = Search(method, data)
            for rep in REPS:
                group = [r for r in rows if r["scenario"] == scenario
                         and r["method"] == method and int(r["rep"]) == rep]
                events = ["build"] if scenario == "static" else ["build", "prefix", "update"]
                assert [r["event"] for r in group] == events + list(map(str, range(1, 31)))
                full = scenario == "static"
                totals = dict(cpu_ns=0, wall_ns=0)
                for r in group:
                    for clock in totals:
                        assert int(r[clock]) >= 0
                        totals[clock] += int(r[clock])
                        assert totals[clock] == int(r["cum_"+clock])
                    event = r["event"]
                    if event in ("build", "update"):
                        full = full or event == "update"
                        if rep == 0:
                            engine.extend(full)
                    else:
                        tau = 4 if event == "prefix" else TAUS[int(event)-1]
                        expected, ties = refs[full][tau]
                        assert F(r["tau"]) == tau
                        assert (len(expected), ties) == (int(r["hits"]), int(r["ties"]))
                        if rep == 0:
                            assert engine.query(tau) == expected
                    if rep == 0 and method == "bounds":
                        assert int(r["pending"]) == sum(len(s.pending) for s in engine.states.values())
    print("Verified reference IDs, ties, update, cache and recorded totals")


def measure(src, path):
    if path.exists():
        raise FileExistsError(path)
    data, refs = prepare(src)
    rows = []
    for rep in REPS:
        for i, scenario in enumerate(("static", "stream")):
            j = (rep+i) % 3
            for pos, method in enumerate(METHODS[j:] + METHODS[:j]):
                rows.extend(trial(data, refs, scenario, rep, pos, method))
    with path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 5 * 3 * (31 + 33)
    print("scenario event clock | direct sorted bounds (median ms) | paired bounds/sorted median min max")
    for scenario in ("static", "stream"):
        for event in ("build", "prefix", "update", "1", "2", "5", "10", "30"):
            if scenario == "static" and event in ("prefix", "update"):
                continue
            for clock in ("wall_ns", "cpu_ns"):
                field = "cum_"+clock if event.isdigit() else clock
                times = {(r["method"], int(r["rep"])): int(r[field])/1e6 for r in rows
                         if r["scenario"] == scenario and r["event"] == event}
                assert len(times) == 15
                ratios = [times["bounds", i]/times["sorted", i] for i in REPS]
                stats = [median(times[m, i] for i in REPS) for m in METHODS]
                print(scenario, event, clock, *(round(x, 3) for x in
                      (*stats, median(ratios), min(ratios), max(ratios))))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Tests require assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--measure", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--archive", type=Path, default=HERE / "timing.csv")
    args = parser.parse_args()
    if args.measure:
        soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU, (120 if soft < 0 else min(soft, 120), hard))
        start = time.perf_counter()
        measure(load(args.root.resolve()), args.measure)
        print(sys.version.split()[0], "wall", time.perf_counter()-start,
              "cpu", time.process_time(), "maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    path = args.measure or args.archive
    if args.check:
        verify(load(args.root.resolve()), path)
    report(path)
