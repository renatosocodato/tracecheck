"""SIEVE round 4. Python 3.12, standard library, Unix."""
import argparse
import csv
import importlib.util
import resource
import sys
import time
from bisect import bisect_right, insort_right
from collections import defaultdict
from itertools import product
from operator import itemgetter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
METHODS = ("IS", "DS", "DB", "HY")
REPS = range(8)
VALUE = itemgetter(0)


class Buckets:
    """Ordered integer bounds with mutable ID sets. Empty buckets are retained."""
    def __init__(self, pairs):
        self.by_value = defaultdict(set)
        for value, key in pairs:
            self.by_value[value].add(key)
        self.values = sorted(self.by_value)

    def above(self, tau):
        result = set()
        for v in self.values[bisect_right(self.values, tau):]:
            result.update(self.by_value[v])
        return result


class Hybrid:
    def __init__(self, data, state, move):
        self.data, self.state, self.move = data, state, move
        self.states = {}

    def extend(self, full):
        fresh = not self.states
        if fresh:
            self.states = {k: self.state(True) for k in self.data}
        # A new crossing can invalidate a previously exact value.
        self.exact = []
        unresolved = []
        for k, (y, gaps, cut) in self.data.items():
            s = self.states[k]
            s.append(y, gaps, 1 if fresh else cut, len(y) if full else cut)
            if self.move and not s.pending:
                self.exact.append((max(s.low, s.extra), k))
            else:
                unresolved.append((k, s))
        self.exact.sort(key=VALUE)
        self.low = Buckets((s.low, k) for k, s in unresolved)
        self.high = Buckets((s.high, k) for k, s in unresolved)

    def query(self, tau):
        result = self.low.above(tau)
        uncertain = self.high.above(tau) - result
        if self.move:
            start = bisect_right(self.exact, tau, key=VALUE)
            result.update(k for _, k in self.exact[start:])
        for k in uncertain:
            s = self.states[k]
            d = s.exact()
            if d > tau:
                result.add(k)
            if self.move:
                self.low.by_value[s.low].remove(k)
                self.high.by_value[s.high].remove(k)
                insort_right(self.exact, (d, k), key=VALUE)
        return result


def make(r3, data, state, method):
    if method in ("IS", "DS"):
        return r3.Index(method, data, state)
    return Hybrid(data, state, method == "HY")


def invariant(engine):
    if not isinstance(engine, Hybrid):
        return
    low = engine.low.above(-1)
    high = engine.high.above(-1)
    exact = {k for d, k in engine.exact}
    assert low == high and not low & exact and low | exact == engine.states.keys()
    assert len(exact) == len(engine.exact)
    assert engine.exact == sorted(engine.exact, key=VALUE)
    for d, k in engine.exact:
        s = engine.states[k]
        assert not s.pending and d == max(s.low, s.extra)
    for k in low:
        s = engine.states[k]
        assert k in engine.low.by_value[s.low] and k in engine.high.by_value[s.high]


def prepare(root):
    spec = importlib.util.spec_from_file_location("round3", root/"portfolio/round3/SIEVE/run.py")
    r3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r3)
    src, data, refs = r3.prepare(root)
    controls = {k: (y, gaps, max(2, len(y)-1))
                for k, c, _, y, gaps, _, _ in src.load(root).cases() if c == "fixed"}
    # Prefix refined at tau=1, suffix changes D from 1 to 5.
    controls["invalidate"] = ([0, 5, 0, 5], [1, 1, 4], 2)
    first = src.load(root)
    oracle = {f: src.oracle(first, controls, f) for f in (False, True)}
    for method in METHODS:
        engine = make(r3, controls, src.State, method)
        for full in (False, True):
            engine.extend(full)
            invariant(engine)
            for tau in (4, 1, 0, *src.TAUS, *reversed(src.TAUS)):
                assert engine.query(tau) == oracle[full][tau][0]
                invariant(engine)
    return r3, src, data, refs


def schedule(r3):
    for rep in REPS:
        for i, (scenario, order) in enumerate(product(r3.SCENARIOS, r3.ORDERS)):
            j = (rep+i) % 4
            methods = METHODS if rep < 4 else METHODS[::-1]
            for pos, method in enumerate(methods[j:] + methods[:j]):
                yield scenario, order, rep, pos, method


def trial(setup, key, counted=False):
    r3, src, data, refs = setup
    scenario, order, rep, pos, method = key
    calls = integrations = 0
    if counted:
        class Counted(src.State):
            def exact(self):
                nonlocal calls, integrations
                if self.pending is not None:
                    calls += 1
                    integrations += len(self.pending)
                return super().exact()
        state = Counted
    else:
        state = src.State
    engine = make(r3, data, state, method)
    full = scenario == "static"
    cpu = wall = 0
    for event, tau in r3.events(scenario, order, src.TAUS):
        full = full or event == "update"
        start = time.perf_counter_ns()
        before = time.process_time_ns()
        if tau is None:
            engine.extend(full)
        else:
            ids = engine.query(tau)
        c = time.process_time_ns()-before
        w = time.perf_counter_ns()-start
        cpu += c
        wall += w
        hits = ties = ""
        if tau is not None:
            expected, ties = refs[full][tau]
            assert ids == expected, (key, event, ids ^ expected)
            hits = len(ids)
            del ids
        row = dict(scenario=scenario, order=order, rep=rep, position=pos, method=method,
                   event=event, tau="" if tau is None else str(tau), hits=hits, ties=ties)
        if counted:
            invariant(engine)
            row.update(candidates=calls if method != "IS" else "",
                       integrated=integrations if method != "IS" else "",
                       exact_ids=len(engine.exact) if method == "HY" else "")
        else:
            row.update(cpu_ns=c, wall_ns=w, cum_cpu_ns=cpu, cum_wall_ns=wall)
        yield row


def work(setup):
    rows = []
    for key in schedule(setup[0]):
        if key[2] == 0:
            rows.extend(trial(setup, key, True))
    return rows


def write(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def verify(setup, rows, counts):
    regenerated = work(setup)
    assert [{k: str(v) for k, v in r.items()} for r in regenerated] == counts
    by_event = {(r["scenario"], r["order"], r["method"], r["event"]): r for r in counts}
    it = iter(rows)
    for key in schedule(setup[0]):
        scenario, order, rep, pos, method = key
        totals = dict(cpu_ns=0, wall_ns=0)
        for event, _ in setup[0].events(scenario, order, setup[1].TAUS):
            row = next(it)
            ref = by_event[scenario, order, method, event]
            assert (int(row["rep"]), int(row["position"])) == (rep, pos)
            for field in ("scenario", "order", "method", "event", "tau", "hits", "ties"):
                assert row[field] == ref[field]
            for clock in totals:
                assert int(row[clock]) >= 0
                totals[clock] += int(row[clock])
                assert totals[clock] == int(row["cum_"+clock])
    assert next(it, None) is None
    print("Verified controls, IDs, timing sums, index membership and operation counts")


def report(rows, counts):
    print("scenario order q clock | IS DS DB HY | HY-IS HY-DS HY-DB (ms) | HY wins | calls DS HY integrated")
    for scenario, order, q in product(("static", "stream"), ("original", "ascending", "descending"), ("1", "30")):
        selected = [r for r in rows if (r["scenario"], r["order"], r["event"]) == (scenario, order, q)]
        ops = {r["method"]: r for r in counts if (r["scenario"], r["order"], r["event"]) == (scenario, order, q)}
        assert ops["DS"]["candidates"] == ops["DB"]["candidates"]
        assert len({ops[m]["integrated"] for m in ("DS","DB","HY")}) == 1
        for clock in ("wall", "cpu"):
            t = {(r["method"], int(r["rep"])): int(r[f"cum_{clock}_ns"])/1e6 for r in selected}
            diffs = [[t["HY",i]-t[m,i] for i in REPS] for m in METHODS[:3]]
            print(scenario, order, q, clock,
                  *(round(median(t[m,i] for i in REPS),3) for m in METHODS),
                  *(round(median(d),3) for d in diffs), *(sum(x<0 for x in d) for d in diffs),
                  ops["DS"]["candidates"], ops["HY"]["candidates"], ops["HY"]["integrated"])


    print("event clock rival | HY wins n median min max (paired ms)")
    for event, clock in product(("1", "30", "update"), ("wall_ns", "cpu_ns")):
        field = ("cum_" if event.isdigit() else "") + clock
        costs = {(r["scenario"], r["order"], r["rep"], r["method"]): int(r[field])
                 for r in rows if r["event"] == event}
        for rival in METHODS[:3]:
            delta = [(v-costs[s,o,i,rival])/1e6 for (s,o,i,m),v in costs.items() if m == "HY"]
            assert len(delta) == (24 if event == "update" else 48)
            print(event, clock, rival, sum(x < 0 for x in delta), len(delta),
                  *(round(v,3) for v in (median(delta), min(delta), max(delta))))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--archive", type=Path, default=HERE/"timing.csv")
    parser.add_argument("--measure", type=Path)
    parser.add_argument("--work", type=Path, default=HERE/"work.csv")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = args.measure or args.archive
    if args.measure and path.exists():
        raise FileExistsError(path)
    if args.measure or args.check:
        soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU, (min(v for v in (150, soft, hard) if v >= 0), hard))
        start = time.perf_counter()
        setup = prepare(args.root.resolve())
    if args.measure:
        rows = [r for key in schedule(setup[0]) for r in trial(setup, key)]
        if not args.work.exists():
            write(args.work, work(setup))
        write(path, rows)
        print(sys.version.split()[0], "wall", time.perf_counter()-start,
              "cpu", time.process_time(), "maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    rows, counts = read(path), read(args.work)
    if args.check:
        verify(setup, rows, counts)
    report(rows, counts)
