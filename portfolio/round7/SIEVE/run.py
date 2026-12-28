"""SIEVE round 7, Python 3.12 standard library, Unix."""
import argparse
import csv
import importlib.util
import json
import random
import resource
import sys
import time
from itertools import product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(8)
CELLS = list(product((0, 1, 5), ("t0", "t2", "t4", "t8", "cycle4", "cycle30")))
METHODS = ("HYc", "ISc")
N = 90


def prepare(root):
    spec = importlib.util.spec_from_file_location("r6", root/"portfolio/round6/SIEVE/run.py")
    r6 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r6)
    return r6, *r6.prepare(root)


def schedule():
    for rep in REPS:
        cells = CELLS.copy()
        random.Random(70700+rep).shuffle(cells)
        for cell in cells:
            methods = METHODS if (rep+CELLS.index(cell)) % 2 == 0 else METHODS[::-1]
            for pos, method in enumerate(methods):
                yield *cell, rep, pos, method


def trial(setup, key):
    r6, r4, r3, src, streams, truth = setup
    u, pattern, rep, pos, method = key
    seq = (int(pattern[1:]),) if pattern.startswith("t") else src.TAUS[:int(pattern[5:])]
    size = N // (u+1)
    events = []
    for i, (version, entries) in enumerate(streams[u]):
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        if not i:
            engine = r6.Search(r4.make(r3, entries, src.State, method[:2]), True)
        engine.extend(entries)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        events.append(["update" if i else "build",version,cpu,wall])
        for stage in ("first","replay"):
            if stage == "replay":
                w = time.perf_counter_ns()
                c = time.process_time_ns()
                engine.cache.clear()
                cpu = time.process_time_ns()-c
                wall = time.perf_counter_ns()-w
                events.append(["reset",version,cpu,wall])
            assert not engine.cache
            for j in range(size):
                tau = seq[(i*size+j) % len(seq)]
                w = time.perf_counter_ns()
                c = time.process_time_ns()
                ids = engine.query(tau)
                cpu = time.process_time_ns()-c
                wall = time.perf_counter_ns()-w
                expected, ties = truth[version][tau]
                assert ids == expected, (key, version, stage, tau, ids ^ expected)
                events.append([stage,version,cpu,wall,str(tau),len(ids),ties])
                del ids
            assert len(engine.cache) == min(size,len(seq))
    return dict(key=key,events=events)


def verify(setup, records):
    refs = {}
    for key, row in zip(schedule(),records,strict=True):
        assert tuple(row["key"]) == key
        u,p,rep,_,m = key
        if not rep:
            refs[u,p,m] = trial(setup,key)["events"]
        for a,b in zip(row["events"],refs[u,p,m],strict=True):
            assert a[:2]+a[4:] == b[:2]+b[4:] and min(a[2:4]) >= 0
    print("Verified schedules, replay, copies, invalidations, IDs and ties")


def crossing(ds):
    # ds[0] is construction. A strict tie interrupts a positive run.
    if ds[0] >= 0:
        return -1
    if ds[-1] <= 0:
        return 0
    return 1+max(i for i,d in enumerate(ds) if d <= 0)


def curves(events, col):
    vals = dict(first=0,replay=0,update=0,reset=0,build=0)
    out = {k: [] for k in ("first","replay","ready","total","actual")}
    for e in events:
        k = e[0]
        vals[k] += e[col]
        if k == "build":
            out["total"].append(vals[k])
            out["actual"].append(vals[k])
        if k == "first":
            out[k].append(vals[k])
            ready = vals[k]+vals["update"]
            out["ready"].append(ready)
            out["total"].append(ready+vals["build"])
        if k == "replay":
            out[k].append(vals[k])
            out["actual"].append(sum(vals.values()))
    assert len(out["total"]) == len(out["actual"]) == N+1
    return out, vals


def analyze(records):
    assert len(records) == len(CELLS)*2*len(REPS)
    data = {(u,p,r,m):row["events"] for row in records for u,p,r,_,m in [row["key"]]}
    summary, traces, individual = [], [], []
    for (u,p), (clock,col) in product(CELLS,(("wall",3),("cpu",2))):
        pairs, phases = [], []
        for rep in REPS:
            (hy,h),(im,s) = (curves(data[u,p,rep,m],col) for m in METHODS)
            pairs.append({k:[(a-b)/1e6 for a,b in zip(hy[k],im[k],strict=True)] for k in hy})
            phases.append({k:(h[k]-s[k])/1e6 for k in h})
        med = {k:[median(xs) for xs in zip(*(d[k] for d in pairs))] for k in pairs[0]}
        for q in range(1,N+1):
            traces.append(dict(updates=u,pattern=p,clock=clock,q=q,
                               **{k:round(v[q-1 if k in ("first","replay","ready") else q],6)
                                  for k,v in med.items()}))
        ds = med["total"]
        ends = [d["total"][-1] for d in pairs]
        xs = [crossing(d["total"]) for d in pairs]
        for rep,d in enumerate(pairs):
            individual.append(dict(updates=u,pattern=p,clock=clock,rep=rep,
                                   build=d["total"][0],total=d["total"][-1],
                                   first_positive=next((i for i,v in enumerate(d["total"]) if v>0),-1),
                                   sustained=xs[rep]))
        row = dict(updates=u,pattern=p,clock=clock,
                   **{k:median(d[k] for d in phases) for k in phases[0]},
                   ready=med["ready"][-1],total=ds[-1],actual=med["actual"][-1],
                   min_ms=min(ends),max_ms=max(ends),HY_wins=sum(d<0 for d in ends),
                   initial_HY=sum(x>=0 for x in xs),crossed=sum(x>0 for x in xs),
                   first_positive=next((i for i,d in enumerate(ds) if d>0),-1),
                   sustained=crossing(ds))
        summary.append({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})
    return summary,traces,individual


def save(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert [crossing(x) for x in ([-1,1,-1,2],[-1,1,0],[1,2],[-1,0,1])] == [3,0,-1,2]
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=HERE.parents[2])
    parser.add_argument("--archive",type=Path,default=HERE/"timing.jsonl")
    parser.add_argument("--measure",type=Path)
    parser.add_argument("--summary",type=Path)
    parser.add_argument("--curves",type=Path)
    parser.add_argument("--pairs",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    for path in (args.measure,args.summary,args.curves,args.pairs):
        if path and path.exists():
            raise FileExistsError(path)
    if args.measure or args.check:
        soft,hard=resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU,(min(v for v in (150,soft,hard) if v>=0),hard))
        start=time.perf_counter()
        setup=prepare(args.root.resolve())
    if args.measure:
        records=[trial(setup,key) for key in schedule()]
        with args.measure.open("x") as f:
            for row in records:
                print(json.dumps(row,separators=(",",":")),file=f)
        print(sys.version.split()[0],"wall",time.perf_counter()-start,"cpu",time.process_time(),
              "maxrss",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    with (args.measure or args.archive).open() as f:
        rows=[json.loads(line) for line in f]
    if args.check:
        verify(setup,rows)
    summary,traces,individual=analyze(rows)
    if args.pairs:
        save(args.pairs,individual)
    if args.summary:
        save(args.summary,summary)
    if args.curves:
        save(args.curves,traces)
    print("updates pattern build first replay total sustained crossed initial_HY")
    for r in summary:
        if r["clock"]=="wall":
            print(*(round(r[k],3) if isinstance(r[k],float) else r[k] for k in
                    ("updates","pattern","build","first","replay","total","sustained","crossed","initial_HY")))


if __name__=="__main__":
    main()
