"""Round 12. Python 3.12 standard library on Unix."""
import argparse
import csv
import importlib.util
import itertools
import json
import os
import random
import resource
import sys
import time
from bisect import bisect_right, insort_right
from fractions import Fraction
from operator import itemgetter
from pathlib import Path
from statistics import median

HERE=Path(__file__).resolve().parent
REPS=range(10)
METHODS=("I","T","A","B","S")
PAIRS=("BI","BT","BA","BS","AS","IS","TS")
VALUE=itemgetter(0)
GRID=list(itertools.product((400,800,1200),(100,200),(1,2,10),(1,2,10),(0,1)))


def choose(n,b):
    return "T" if b>=16 and 8*b>=n else "I"


def route(n,b):
    if choose(n,b)=="I":
        return "I"
    return "T" if 4*b>=n else "probe"


def probe(old,batch):
    n=len(old)
    keys=[d for d,_ in batch[:8]]
    repeats=8-len(set(keys))
    wide=min(keys)<=old[n//4-1][0] and max(keys)>=old[3*n//4][0]
    return ("T" if repeats>=2 and not wide else "I"),repeats,int(wide)


def decision(old,batch):
    n,b=len(old),len(batch)
    method=route(n,b)
    if method=="probe":
        return probe(old,batch)
    return method,"",""


def schedule(names,methods):
    for rep in range(2*len(methods)):
        keys=list(names)
        random.Random(12000+rep).shuffle(keys)
        for key in keys:
            i=(rep+names.index(key))%len(methods)
            seq=methods if rep<len(methods) else methods[::-1]
            for pos,m in enumerate(seq[i:]+seq[:i]):
                yield key,rep,pos,m


def sample(key,rep):
    n,b,g,m,tie=key
    old=[(Fraction(j),j) for j in range(n)]
    order=list(range(b))
    random.Random(120000+10*b+rep).shuffle(order)
    batch=[]
    size=b//g
    for j in order:
        rank=(2*(j//size)+1)*n//(2*g)
        offset=(j%size)//m
        d=Fraction(rank-1)+Fraction(offset+1-tie,size//m+1)
        assert bisect_right(old,d,key=VALUE)==rank
        batch.append((d,n+j))
    assert len(set(d for d,_ in batch))==b//m
    expected=[x for _,x in sorted(enumerate(old+batch),key=lambda z:(z[1][0],z[0]))]
    return old,batch,expected


def insert(old,batch,method):
    if method=="A":
        method=choose(len(old),len(batch))
    elif method=="B":
        method=route(len(old),len(batch))
    if method=="I":
        for d,k in batch:
            insort_right(old,(d,k),key=VALUE)
    else:
        pending=[(d,k) for d,k in batch]
        if method=="probe" and probe(old,pending)[0]=="I":
            for item in pending:
                insort_right(old,item,key=VALUE)
        else:
            old.extend(pending)
            old.sort(key=VALUE)


def isolated():
    rows=[]
    for key,rep,pos,m in schedule(GRID,"ITAB"):
        if not pos:
            old,batch,expected=sample(key,rep)
        n,b,g,mult,tie=key
        copies=3
        lists=[old.copy() for _ in range(copies)]
        w=time.perf_counter_ns()
        c=time.process_time_ns()
        for previous in lists:
            insert(previous,batch,m)
        cpu=time.process_time_ns()-c
        wall=time.perf_counter_ns()-w
        assert all(v==expected for v in lists)
        selected,repeats,wide=decision(old,batch)
        rows.append(dict(n=n,b=b,gaps=g,mult=mult,tie=tie,rep=rep,pos=pos,method=m,
                         selected=selected,repeats=repeats,wide=wide,copies=copies,cpu_ns=cpu,wall_ns=wall))
    return rows


def surface(rows):
    results=[]
    for clock in ("cpu","wall"):
        records={(*(int(r[k]) for k in ("n","b","gaps","mult","tie","rep")),r["method"]):r for r in rows}
        assert len(records)==len(rows)==len(GRID)*32
        for key in GRID:
            n,b,g,mult,tie=key
            times={m:[int(records[*key,j,m][clock+"_ns"])/3000 for j in range(8)] for m in "ITAB"}
            best=min("IT",key=lambda m:median(times[m]))
            selected=[records[*key,j,"B"]["selected"] for j in range(8)]
            chosen=[times[m][j] for j,m in enumerate(selected)]
            row=dict(n=n,b=b,gaps=g,mult=mult,tie=tie,clock=clock,A=choose(n,b),route=route(n,b),
                     best=best,B_T=selected.count("T"),B_match=selected.count(best))
            for m in "ITAB":
                row[m+"_us"]=median(times[m])
            for label,a,z in (("TI","T","I"),("BI","B","I"),("BT","B","T"),("BA","B","A"),
                              ("decision","B",None),("gap","B",best)):
                diffs=[v-w for v,w in zip(times[a],times[z] if z else chosen)]
                row[label]=median(diffs)
                if label=="BA":
                    row.update(min_us=min(diffs),max_us=max(diffs),B_wins=sum(d<0 for d in diffs))
            results.append(row)
    return results


def prepare(root):
    spec=importlib.util.spec_from_file_location("r10",root/"portfolio/round10/SIEVE/run.py")
    r10=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r10)
    spec=importlib.util.spec_from_file_location("r9",root/"portfolio/round9/SIEVE/run.py")
    r9=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r9)
    r6,r4,r3,src,tasks=r9.prepare(root)

    class Switched(r4.Hybrid):
        def query(self,tau):
            result=self.low.above(tau)
            uncertain=self.high.above(tau)-result
            start=bisect_right(self.exact,tau,key=VALUE)
            result.update(k for _,k in self.exact[start:])
            method=self.method
            if method=="A":
                method=choose(len(self.exact),len(uncertain))
            elif method=="B":
                method=route(len(self.exact),len(uncertain))
            if method!="I":
                batch=[]
                for k in uncertain:
                    s=self.states[k]
                    d=s.exact()
                    if d>tau:
                        result.add(k)
                    self.low.by_value[s.low].remove(k)
                    self.high.by_value[s.high].remove(k)
                    batch.append((d,k))
                if batch:
                    if method=="probe" and probe(self.exact,batch)[0]=="I":
                        for item in batch:
                            insort_right(self.exact,item,key=VALUE)
                    else:
                        self.exact.extend(batch)
                        self.exact.sort(key=VALUE)
            else:
                for k in uncertain:
                    s=self.states[k]
                    d=s.exact()
                    if d>tau:
                        result.add(k)
                    self.low.by_value[s.low].remove(k)
                    self.high.by_value[s.high].remove(k)
                    insort_right(self.exact,(d,k),key=VALUE)
            return result

    def make(data,method,state):
        if method=="S":
            base=r4.make(r3,data,state,"IS")
        else:
            base=Switched(data,state,True)
            base.method=method
        engine=r6.Search(base,True)
        engine.extend(data)
        return engine
    return r10,(make,tasks,src.State,r4.invariant)

def audit(setup):
    make,tasks,state,invariant = setup
    batches = {}
    counts = []
    for name,(data,truth,seq) in tasks.items():
        logs = {m:[] for m in "IATB"}
        class Observed(state):
            def exact(self):
                assert self.pending
                events = tuple(self.pending)
                d = super().exact()
                logs[self.method].append((self.key,d,events))
                return d
        engines = {m:make(data,m,Observed) for m in "IATB"}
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
            assert logs["I"]==logs["A"]==logs["T"]==logs["B"]
            after = engines["I"].base.exact
            for tag,eng in engines.items():
                if eng.base.exact!=after:
                    raise AssertionError((name,q,tag,len(after),len(eng.base.exact),next(((i,a,b) for i,(a,b) in enumerate(zip(after,eng.base.exact)) if a!=b),None)))
            batch = [(d,k) for k,d,_ in logs["I"]]
            assert len(after)==len(old)+len(batch)
            if batch:
                batches[name,q] = old,batch,after.copy()
            selected,repeats,wide=decision(old,batch)
            counts.append(dict(B=selected if batch else "",repeats=repeats,wide=wide,name=name,q=q,tau=str(t),before=len(old),batch=len(batch),choice=choose(len(old),len(batch)) if batch else "",
                               transitions=sum(len(v) for _,_,v in logs["I"]),hits=len(truth[t])))
    return batches,counts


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


def verify(r10,setup,records,base,iso):
    _,counts=audit(setup)
    assert read(base/"work.csv")==[{k:str(v) for k,v in x.items()} for x in counts]
    for key,row in zip(schedule(list(setup[1]),METHODS),records,strict=True):
        assert tuple(row["key"])==key
        assert len(row["times"])==len(setup[1][key[0]][2])+1
        assert all(min(t)>=0 for t in row["times"])
        if not key[1]:
            r10.trial(setup,key)
    for (key,r,pos,m),row in zip(schedule(GRID,"ITAB"),iso,strict=True):
        assert key==tuple(int(row[k]) for k in ("n","b","gaps","mult","tie"))
        assert (r,pos,m)==(int(row["rep"]),int(row["pos"]),row["method"])
        assert int(row["copies"])==3
        if not pos:
            old,batch,expected=sample(key,r)
        assert tuple(map(str,decision(old,batch)))==tuple(row[k] for k in ("selected","repeats","wide"))
        previous=old.copy()
        insert(previous,batch,m)
        assert previous==expected
    print("Verified stable order, IDs, transitions, decisions, schedules and grid")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert [route(800,k) for k in (99,100,199,200)]==["I","probe","probe","T"]
    assert [crossing(v) for v in ([-1,1,-1,2],[-1,1,-1],[1,0,-1])]==[3,0,2]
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
        r10,setup=prepare(args.root.resolve())
    if args.measure:
        _,counts=audit(setup)
        records=[r10.trial(setup,key) for key in schedule(list(setup[1]),METHODS)]
        iso=isolated()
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
        verify(r10,setup,records,base,iso)
    results=surface(iso)
    summary,curves=analyze(records)
    for path,table in zip(("summary.csv","curves.csv","surface.csv"),(summary,curves,results)):
        if args.measure:
            save(base/path,table)
        assert read(base/path)==[{k:str(v) for k,v in r.items()} for r in table]
    print("Queries",sum(len(v["times"])-1 for v in records))
    for clock in ("wall","cpu"):
        g=[r for r in results if r["clock"]==clock and r["route"]=="probe"]
        print(clock,"probe matches B A",sum(r["B_match"] for r in g),
              8*sum(r["A"]==r["best"] for r in g),"decision us",median(r["decision"] for r in g))
        for pair in PAIRS[:4]:
            h=[r for r in summary if r["clock"]==clock and r["pair"]==pair and r["q"]==90]
            print(pair,median(r["total"] for r in h),sum(r["wins"] for r in h))


if __name__=="__main__":
    main()
