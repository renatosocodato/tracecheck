"""SIEVE round 10. Standard library, Python 3.12, Unix."""
import argparse
import csv
import heapq
import importlib.util
import itertools
import json
import os
import random
import resource
import sys
import time
from bisect import bisect_right, insort_right
from operator import itemgetter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(8)
METHODS = ("I","M","T","S")
PAIRS = ("MI","TI","IS","MS","TS")
VALUE = itemgetter(0)


def combine(old, batch, method):
    if not batch:
        return old
    if method == "M":
        batch.sort(key=VALUE)
        return list(heapq.merge(old,batch,key=VALUE))
    assert method == "T"
    old.extend(batch)
    old.sort(key=VALUE)
    return old


def prepare(root):
    spec = importlib.util.spec_from_file_location("r9",root/"portfolio/round9/SIEVE/run.py")
    r9 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r9)
    r6,r4,r3,src,tasks = r9.prepare(root)

    class Batched(r4.Hybrid):
        def query(self,tau):
            result = self.low.above(tau)
            uncertain = self.high.above(tau) - result
            start = bisect_right(self.exact,tau,key=VALUE)
            result.update(k for _,k in self.exact[start:])
            batch = []
            for k in uncertain:
                s = self.states[k]
                d = s.exact()
                if d > tau:
                    result.add(k)
                self.low.by_value[s.low].remove(k)
                self.high.by_value[s.high].remove(k)
                batch.append((d,k))
            self.exact = combine(self.exact,batch,self.method)
            return result

    def make(data,method,state):
        if method in ("I","S"):
            base = r4.make(r3,data,state,"HY" if method=="I" else "IS")
        else:
            base = Batched(data,state,True)
            base.method = method
        engine = r6.Search(base,True)
        engine.extend(data)
        return engine
    return make,tasks,src.State,r4.invariant


def audit(setup):
    make,tasks,state,invariant = setup
    batches = {}
    counts = []
    for name,(data,truth,seq) in tasks.items():
        logs = {m:[] for m in "IMT"}
        class Observed(state):
            def exact(self):
                assert self.pending
                events = tuple(self.pending)
                d = super().exact()
                logs[self.method].append((self.key,d,events))
                return d
        engines = {m:make(data,m,Observed) for m in "IMT"}
        for m,e in engines.items():
            for k,s in e.base.states.items():
                s.method,s.key = m,k
        for q,t in enumerate(seq,1):
            old = engines["I"].base.exact.copy()
            for m,e in engines.items():
                logs[m].clear()
                assert e.query(t)==truth[t]
                if logs[m]:
                    invariant(e.base)
            assert logs["I"]==logs["M"]==logs["T"]
            after = engines["I"].base.exact
            for tag,eng in engines.items():
                if eng.base.exact!=after:
                    raise AssertionError((name,q,tag,len(after),len(eng.base.exact),next(((i,a,b) for i,(a,b) in enumerate(zip(after,eng.base.exact)) if a!=b),None)))
            batch = [(d,k) for k,d,_ in logs["I"]]
            assert len(after)==len(old)+len(batch)
            if batch:
                batches[name,q] = old,batch,after.copy()
            counts.append(dict(name=name,q=q,tau=str(t),before=len(old),batch=len(batch),
                               transitions=sum(len(v) for _,_,v in logs["I"]),hits=len(truth[t])))
    return batches,counts


def order(names,methods):
    for rep in REPS:
        keys = list(names)
        random.Random(10100+rep).shuffle(keys)
        for key in keys:
            i = (rep+names.index(key))%len(methods)
            seq = methods if rep<4 else methods[::-1]
            for pos,m in enumerate(seq[i:]+seq[:i]):
                yield key,rep,pos,m


def trial(setup,key):
    make,tasks,state,_ = setup
    name,rep,pos,m = key
    data,truth,seq = tasks[name]
    w = time.perf_counter_ns()
    c = time.process_time_ns()
    engine = make(data,m,state)
    cpu = time.process_time_ns()-c
    wall = time.perf_counter_ns()-w
    times = [[cpu,wall]]
    for t in seq:
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        ids = engine.query(t)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        assert ids==truth[t], (key,t,ids^truth[t])
        times.append([cpu,wall])
        del ids
    return dict(key=key,times=times)


def isolated(batches):
    rows = []
    for (name,q),rep,pos,m in order(list(batches),"IMT"):
        old,batch,expected = batches[name,q]
        copies = 12 if len(batch)<100 else 3
        lists = [old.copy() for _ in range(copies)]
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        for i,previous in enumerate(lists):
            if m=="I":
                for d,k in batch:
                    insort_right(previous,(d,k),key=VALUE)
            else:
                pending = [(d,k) for d,k in batch]
                lists[i] = combine(previous,pending,m)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        assert all(v==expected for v in lists)
        rows.append(dict(name=name,q=q,rep=rep,pos=pos,method=m,before=len(old),batch=len(batch),
                         copies=copies,cpu_ns=cpu,wall_ns=wall))
    return rows


def maintenance(rows):
    results = []
    for clock in ("cpu","wall"):
        costs = {(r["name"],int(r["q"]),int(r["rep"]),r["method"]):
                 int(r[clock+"_ns"])/int(r["copies"])/1000 for r in rows}
        assert len(costs)==len(rows)
        events = {(r["name"],int(r["q"])):int(r["batch"]) for r in rows}
        for a,b in ("MI","TI"):
            for lo,hi in ((1,9),(10,99),(100,1200)):
                diffs = [median(costs[n,q,j,a]-costs[n,q,j,b] for j in REPS)
                         for (n,q),size in events.items() if lo<=size<=hi]
                if diffs:
                    results.append(dict(clock=clock,pair=a+b,lower=lo,n=len(diffs),
                                        delta_us=median(diffs),min_us=min(diffs),max_us=max(diffs),
                                        wins=sum(d<0 for d in diffs)))
    return results


def crossing(ds):
    if ds[0]==0 or ds[0]*ds[-1]>=0:
        return 0
    return 1+max(i for i,v in enumerate(ds) if v*ds[-1]<=0)


def analyze(records):
    raw = {(n,r,m):v["times"] for v in records for n,r,_,m in [v["key"]]}
    assert len(raw)==len(records)
    summary,curves = [],[]
    for name in sorted({k[0] for k in raw}):
        for col,clock in enumerate(("cpu","wall")):
            for a,b in PAIRS:
                pairs = []
                for rep in REPS:
                    seq = [x[col]-y[col] for x,y in zip(raw[name,rep,a],raw[name,rep,b],strict=True)]
                    pairs.append(list(itertools.accumulate(seq)))
                ds = [median(z) for z in zip(*pairs)]
                for q in range(1,len(ds)):
                    totals = [v[q] for v in pairs]
                    queries = [v[q]-v[0] for v in pairs]
                    curves.append(dict(name=name,clock=clock,pair=a+b,q=q,build=ds[0]/1e6,
                                       query=median(queries)/1e6,total=ds[q]/1e6,
                                       wins=sum(x<0 for x in totals)))
                summary.append(dict(**curves[-1],min_ms=min(totals)/1e6,max_ms=max(totals)/1e6,
                                    phase_flip=int(ds[-1]*median(queries)<0),
                                    sustained=crossing(ds),pair_flips=sum(crossing(v)>0 for v in pairs)))
    return summary,curves


def save(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check(setup,records,base,iso):
    batches,counts = audit(setup)
    assert read(base/"work.csv")==[{k:str(v) for k,v in x.items()} for x in counts]
    for key,row in zip(order(list(setup[1]),METHODS),records,strict=True):
        assert tuple(row["key"])==key
        assert len(row["times"])==len(setup[1][key[0]][2])+1
        assert all(min(t)>=0 for t in row["times"])
        if not key[1]:
            trial(setup,key)
    for ((n,q),r,pos,m),row in zip(order(list(batches),"IMT"),iso,strict=True):
        assert (n,q,r,pos,m)==(row["name"],int(row["q"]),int(row["rep"]),int(row["pos"]),row["method"])
        old,batch,expected=batches[n,q]
        assert len(old)==int(row["before"]) and len(batch)==int(row["batch"])
        assert int(row["copies"])==(12 if len(batch)<100 else 3)
        if not r and m!="I":
            assert combine(old.copy(),batch.copy(),m)==expected
    print("Verified reference IDs, ordered states, event streams, transitions and schedules")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert [crossing(v) for v in ([-1,1,-1,2],[-1,1,-1],[1,0,-1])] == [3,0,2]
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=HERE.parents[2])
    parser.add_argument("--archive",type=Path,default=HERE/"first")
    parser.add_argument("--measure",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    base=args.measure or args.archive
    if args.measure and base.exists():
        raise FileExistsError(base)
    if args.measure or args.check:
        if os.getenv("PYTHONHASHSEED")!="0":
            os.execve(sys.executable,[sys.executable,"-B",*sys.argv],dict(os.environ,PYTHONHASHSEED="0"))
        soft,hard=resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU,(min(v for v in (150,soft,hard) if v>=0),hard))
        start=time.perf_counter()
        setup=prepare(args.root.resolve())
    if args.measure:
        batches,counts=audit(setup)
        records=[trial(setup,key) for key in order(list(setup[1]),METHODS)]
        iso=isolated(batches)
        base.mkdir()
        save(base/"work.csv",counts)
        save(base/"maintenance.csv",iso)
        with (base/"timing.jsonl").open("x") as f:
            for row in records:
                print(json.dumps(row,separators=(",",":")),file=f)
        print(sys.version.split()[0],"wall",time.perf_counter()-start,"cpu",time.process_time(),
              "maxrss",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    records=[json.loads(line) for line in (base/"timing.jsonl").read_text().splitlines()]
    iso=read(base/"maintenance.csv")
    if args.check:
        check(setup,records,base,iso)
    results=maintenance(iso)
    for path,table in zip(("summary.csv","curves.csv","isolated.csv"),(*analyze(records),results)):
        if args.measure:
            save(base/path,table)
        assert read(base/path)==[{k:str(v) for k,v in r.items()} for r in table]
    print("Queries",sum(len(v["times"])-1 for v in records))
    for r in results:
        if r["clock"]=="wall":
            print(r["pair"],r["lower"],r["n"],round(r["delta_us"],3),r["wins"])


if __name__=="__main__":
    main()
