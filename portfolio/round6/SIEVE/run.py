"""SIEVE round 6. Python 3.12 standard library, Unix."""
import argparse
import csv
import importlib.util
import random
import resource
import sys
import time
from itertools import product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(8)
METHODS = ("IS", "ISc", "HY", "HYc")
PATTERNS = ("t0", "t2", "t4", "t8", "cycle4", "cycle30")
CELLS = list(product((0, 1, 5), (30, 90), PATTERNS))
PAIRS = (("ISc","IS"), ("HYc","HY"), ("HYc","ISc"), ("HY","IS"))


class Search:
    def __init__(self, base, memo):
        self.base = base
        self.cache = {} if memo else None

    def extend(self, entries):
        if self.cache is not None:
            self.cache.clear()
        self.base.data = entries
        self.base.extend(True)

    def query(self, tau):
        if self.cache is None:
            return self.base.query(tau)
        ids = self.cache.get(tau)
        if ids is None:
            ids = self.base.query(tau)
            self.cache[tau] = ids
        return ids.copy()


def prepare(root):
    spec = importlib.util.spec_from_file_location("r5", root/"portfolio/round5/SIEVE/run.py")
    r5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r5)
    setup = r5.prepare(root)
    r4, r3, src, streams, truth = setup
    for method in METHODS:
        engine = Search(r4.make(r3, streams[5][0][1], src.State, method[:2]), method.endswith("c"))
        for j, entries in streams[5]:
            engine.extend(entries)
            assert not engine.cache
            for tau in src.TAUS:
                expected = truth[j][tau][0]
                ids = engine.query(tau)
                assert ids == expected
                ids.add("mutated")
                assert engine.query(tau) == expected
            r4.invariant(engine.base)
    return setup


def schedule():
    for rep in REPS:
        cells = CELLS.copy()
        random.Random(60600+rep).shuffle(cells)
        for cell in cells:
            offset = (rep+CELLS.index(cell)) % 4
            methods = METHODS if rep < 4 else METHODS[::-1]
            for pos, method in enumerate(methods[offset:]+methods[:offset]):
                yield *cell, rep, pos, method


def trial(setup, key):
    r4, r3, src, streams, truth = setup
    u, q, pattern, rep, pos, method = key
    stream = streams[u]
    seq = (int(pattern[1:]),) if pattern.startswith("t") else src.TAUS[:int(pattern[5:])]
    per = q // len(stream)
    assert per*len(stream) == q
    cached = method.endswith("c")
    totals = {p+"_"+c:0 for p in ("build","update","query") for c in ("cpu","wall")}
    n = hits = ties = output = invalidated = peak_ids = 0
    for i, (version, entries) in enumerate(stream):
        phase = "update" if i else "build"
        if i and cached:
            invalidated += len(engine.cache)
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        if not i:
            engine = Search(r4.make(r3, entries, src.State, method[:2]), cached)
        engine.extend(entries)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        totals[phase+"_cpu"] += cpu
        totals[phase+"_wall"] += wall
        assert not engine.cache
        for _ in range(per):
            tau = seq[n % len(seq)]
            w = time.perf_counter_ns()
            c = time.process_time_ns()
            ids = engine.query(tau)
            cpu = time.process_time_ns()-c
            wall = time.perf_counter_ns()-w
            totals["query_cpu"] += cpu
            totals["query_wall"] += wall
            expected, tied = truth[version][tau]
            assert ids == expected, (key, version, tau, ids ^ expected)
            output += len(ids)
            ties += tied
            n += 1
            del ids
        if cached:
            hits += per-len(engine.cache)
            peak_ids = max(peak_ids, sum(map(len, engine.cache.values())))
    assert n == q
    assert hits == (max(0,per-len(seq))*len(stream) if cached else 0)
    assert invalidated == (u*min(per,len(seq)) if cached else 0)
    for clock in ("cpu","wall"):
        totals["total_"+clock] = sum(totals[p+"_"+clock] for p in ("build","update","query"))
    return dict(updates=u,q=q,pattern=pattern,rep=rep,position=pos,method=method,
                hits=hits,invalidated=invalidated,peak_ids=peak_ids,output=output,ties=ties,**totals)


def verify(setup, rows):
    reference = {}
    for key, row in zip(schedule(),rows,strict=True):
        u,q,p,r,pos,m = key
        assert (int(row["updates"]),int(row["q"]),row["pattern"],int(row["rep"]),
                int(row["position"]),row["method"]) == key
        if not r:
            reference[u,q,p,m] = trial(setup,key)
        for k in ("hits","invalidated","peak_ids","output","ties"):
            assert int(row[k]) == reference[u,q,p,m][k]
        for clock in ("cpu","wall"):
            vals = [int(row[p+"_"+clock]) for p in ("build","update","query")]
            assert min(vals) >= 0 and sum(vals) == int(row["total_"+clock])
    print("Verified IDs, ties, copies, invalidations, order and phase sums")


def stats(rows):
    assert len(rows) == len(CELLS)*len(METHODS)*len(REPS)
    for u,q,p in CELLS:
        cell = {(int(r["rep"]),r["method"]):r for r in rows
                if (int(r["updates"]),int(r["q"]),r["pattern"]) == (u,q,p)}
        assert len(cell) == 32
        for k in ("output","ties"):
            assert len({r[k] for r in cell.values()}) == 1
        for clock in ("wall","cpu"):
            def costs(method,phase):
                return [int(cell[i,method][phase+"_"+clock])/1e6 for i in REPS]
            for a,b in PAIRS:
                x,y = costs(a,"total"),costs(b,"total")
                d = [v-w for v,w in zip(x,y)]
                result = dict(updates=u,q=q,pattern=p,clock=clock,A=a,B=b,
                              hits=cell[0,"ISc"]["hits"],A_ms=median(x),B_ms=median(y),
                              delta_ms=median(d),min_ms=min(d),max_ms=max(d),
                              ratio=median(v/w for v,w in zip(x,y)),wins=sum(v<0 for v in d))
                for phase in ("build","update","query"):
                    result[phase+"_delta_ms"] = median(v-w for v,w in zip(costs(a,phase),costs(b,phase)))
                yield {k:round(v,6) if isinstance(v,float) else v for k,v in result.items()}


def save(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=HERE.parents[2])
    parser.add_argument("--archive",type=Path,default=HERE/"timing.csv")
    parser.add_argument("--measure",type=Path)
    parser.add_argument("--summary",type=Path)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    for path in (args.measure,args.summary):
        if path and path.exists():
            raise FileExistsError(path)
    if args.measure or args.check:
        soft,hard = resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU,(min(v for v in (150,soft,hard) if v>=0),hard))
        start = time.perf_counter()
        setup = prepare(args.root.resolve())
    if args.measure:
        save(args.measure,[trial(setup,key) for key in schedule()])
        print(sys.version.split()[0],"wall",time.perf_counter()-start,"cpu",time.process_time(),
              "maxrss",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    with (args.measure or args.archive).open() as f:
        rows = list(csv.DictReader(f))
    if args.check:
        verify(setup,rows)
    summary = list(stats(rows))
    if args.summary:
        save(args.summary,summary)
    print("updates q pattern hits HYc-ISc wall_ms HYc_wins")
    for r in summary:
        if (r["clock"],r["A"],r["B"]) == ("wall","HYc","ISc"):
            print(*(r[k] for k in ("updates","q","pattern","hits","delta_ms","wins")))


if __name__ == "__main__":
    main()
