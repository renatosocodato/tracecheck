"""Single-query cost, including the second scan. Does not overwrite raw timings."""
import csv
import sys
import time
from pathlib import Path
from statistics import median
from run import cases, bounds, transitions, TAUS, ROOT


def direct(y, dt, tau):
    return transitions(y, dt)[0] > tau


def filtered(y, dt, tau):
    low, high = bounds(y, dt)
    if low > tau:
        return True
    if high <= tau:
        return False
    return direct(y, dt, tau)


def measure(out):
    data = [(y, dt) for _, cadence, _, y, dt, _, _ in cases() if cadence != "fixed"]
    assert len(data) == 1200
    with out.open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["tau","rep","order","method","cpu_ns","elapsed_ns","positive"])
        for rep in range(5):
            for i, tau in enumerate(TAUS):
                methods = (direct, filtered)
                if (rep+i) % 2:
                    methods = methods[::-1]
                answers = []
                for order, fn in enumerate(methods):
                    start = time.perf_counter_ns()
                    cpu = time.process_time_ns()
                    result = [fn(y, dt, tau) for y, dt in data]
                    cost = time.process_time_ns()-cpu
                    elapsed = time.perf_counter_ns()-start
                    answers.append(result)
                    writer.writerow([tau, rep, order, fn.__name__, cost, elapsed, sum(result)])
                assert answers[0] == answers[1]


def report(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 40
    for tau in TAUS:
        for clock in ("cpu_ns", "elapsed_ns"):
            pairs = {(int(r["rep"]), r["method"]):int(r[clock])/1e6
                     for r in rows if int(r["tau"]) == tau}
            d, f = ([pairs[j, method] for j in range(5)] for method in ("direct","filtered"))
            ratios = [v/u for u,v in zip(d,f)]
            print(tau,clock,*(round(x,3) for x in
                  (median(d), median(f), median(ratios), min(ratios), max(ratios))))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        measure(path)
    else:
        path = ROOT/"timing.csv"
    report(path)
