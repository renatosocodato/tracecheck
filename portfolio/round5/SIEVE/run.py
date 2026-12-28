"""SIEVE round 5. Python 3.12, standard library on Unix."""
import argparse
import csv
import importlib.util
import random
import resource
import sys
import time
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(8)
CELLS = [(0, 1, 1)] + list(product((0, 1, 5), (6, 30, 90), (1, 4, 30)))
METHODS = ("HY", "IS")


def prepare(root):
    spec = importlib.util.spec_from_file_location("r4", root/"portfolio/round4/SIEVE/run.py")
    r4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r4)
    r3, src, data, refs = r4.prepare(root)
    first = src.load(root)
    # Five increments of the last 10%. Adjacent chunks share one endpoint.
    versions = [{} for _ in range(6)]
    for k, (y, gaps, cut) in data.items():
        prev = 1
        for j in range(6):
            end = cut + (len(y)-cut)*j//5
            assert end > prev
            versions[j][k] = (y[:end], gaps[:end-1], prev)
            prev = end
    # Independent rational enumeration on each intermediate version.
    truth = {0: refs[False], 5: refs[True]}
    for j in range(1, 5):
        truth[j] = src.oracle(first, versions[j], True)
    streams = {0: [(5, versions[5])], 5: list(enumerate(versions)),
               1: [(0, versions[0]), (5, data)]}
    for u, stream in streams.items():
        assert len(stream) == u+1
        for method in METHODS:
            engine = r4.make(r3, stream[0][1], src.State, method)
            for j, entries in stream:
                engine.data = entries
                engine.extend(True)
                r4.invariant(engine)
                for tau in (*src.TAUS, 4, 4):
                    assert engine.query(tau) == truth[j][tau][0]
                r4.invariant(engine)
    return r4, r3, src, streams, truth


def schedule():
    for rep in REPS:
        cells = CELLS.copy()
        random.Random(50500+rep).shuffle(cells)
        for cell in cells:
            methods = METHODS if (rep+CELLS.index(cell)) % 2 == 0 else METHODS[::-1]
            for pos, method in enumerate(methods):
                yield *cell, rep, pos, method


def trial(setup, key):
    r4, r3, src, streams, truth = setup
    updates, q, cycle, rep, pos, method = key
    stream = streams[updates]
    per, rem = divmod(q, len(stream))
    assert not rem
    seq = src.TAUS[:cycle]
    engine = r4.make(r3, stream[0][1], src.State, method)
    result = dict(updates=updates, q=q, cycle=cycle, distinct=min(q, cycle),
                  rep=rep, position=pos, method=method)
    totals = {f"{phase}_{clock}": 0 for phase in ("build","update","query") for clock in ("cpu","wall")}
    hits = ties = n = 0
    for i, (version, entries) in enumerate(stream):
        phase = "update" if i else "build"
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        engine.data = entries
        engine.extend(True)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        totals[phase+"_cpu"] += cpu
        totals[phase+"_wall"] += wall
        for _ in range(per):
            tau = seq[n % cycle]
            w = time.perf_counter_ns()
            c = time.process_time_ns()
            ids = engine.query(tau)
            cpu = time.process_time_ns()-c
            wall = time.perf_counter_ns()-w
            totals["query_cpu"] += cpu
            totals["query_wall"] += wall
            expected, tied = truth[version][tau]
            assert ids == expected, (key, version, tau, ids ^ expected)
            hits += len(ids)
            ties += tied
            n += 1
            del ids
    assert n == q
    for clock in ("cpu", "wall"):
        totals["total_"+clock] = sum(totals[p+"_"+clock] for p in ("build","update","query"))
    return dict(result, hits=hits, ties=ties, **totals)


def verify(setup, rows):
    for key, row in zip(schedule(), rows, strict=True):
        u, q, cycle, rep, pos, method = key
        assert tuple(int(row[k]) for k in ("updates","q","cycle","rep","position")) == key[:5]
        assert row["method"] == method
        if rep == 0:
            replay = trial(setup, key)
            for name in ("distinct","hits","ties"):
                assert str(replay[name]) == row[name]
        for clock in ("cpu","wall"):
            costs = [int(row[p+"_"+clock]) for p in ("build","update","query")]
            assert min(costs) >= 0 and sum(costs) == int(row["total_"+clock])
            assert (int(row["update_"+clock]) == 0) == (u == 0) or clock == "cpu"
    print("Verified windows, controls, IDs, ties, phases and schedule")


def summary(rows):
    assert len(rows) == len(CELLS)*len(REPS)*2
    for u, q, cycle in CELLS:
        cell = {(int(r["rep"]),r["method"]):r for r in rows
                if tuple(int(r[k]) for k in ("updates","q","cycle")) == (u,q,cycle)}
        assert len(cell) == 2*len(REPS)
        for k in ("hits","ties","distinct"):
            assert len({r[k] for r in cell.values()}) == 1
        for clock in ("wall","cpu"):
            def costs(method, phase="total"):
                return [int(cell[i,method][phase+"_"+clock])/1e6 for i in REPS]
            hy, direct = costs("HY"), costs("IS")
            d = [a-b for a,b in zip(hy,direct)]
            ratios = [a/b for a,b in zip(hy,direct)]
            row = dict(updates=u,q=q,cycle=cycle,distinct=min(cycle,q),clock=clock,
                       HY_ms=median(hy),IS_ms=median(direct),delta_ms=median(d),
                       min_ms=min(d),max_ms=max(d),ratio=median(ratios),wins=sum(x<0 for x in d))
            for phase in ("build","update","query"):
                row[phase+"_delta_ms"] = median(a-b for a,b in zip(costs("HY",phase),costs("IS",phase)))
            yield {k: round(v,6) if isinstance(v,float) else v for k,v in row.items()}


def save(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--archive", type=Path, default=HERE/"timing.csv")
    parser.add_argument("--measure", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = args.measure or args.archive
    for target in (args.measure, args.summary):
        if target and target.exists():
            raise FileExistsError(target)
    if args.measure or args.check:
        soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU, (min(v for v in (150,soft,hard) if v>=0),hard))
        start = time.perf_counter()
        setup = prepare(args.root.resolve())
    if args.measure:
        save(path, [trial(setup,key) for key in schedule()])
        print(sys.version.split()[0], "wall", time.perf_counter()-start, "cpu", time.process_time(),
              "maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    if args.check:
        verify(setup, rows)
    stats = list(summary(rows))
    if args.summary:
        save(args.summary, stats)
    print("updates q cycle delta_wall_ms HY_wins")
    for r in stats:
        if r["clock"] == "wall":
            print(r["updates"],r["q"],r["cycle"],round(r["delta_ms"],3),r["wins"])


if __name__ == "__main__":
    main()
