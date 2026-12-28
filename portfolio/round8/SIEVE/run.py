"""SIEVE round 8. Python 3.12 standard library on Unix."""
import argparse
import csv
import importlib.util
import json
import random
import resource
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(6)
ORDERS = ("original","ascending","descending","shuffle","early","late")
CELLS = list(product((0,1,5),ORDERS,("cycles","blocks")))


def sequences(src, data):
    taus = list(src.TAUS)
    random_order = taus.copy()
    random.Random(808).shuffle(random_order)
    orders = dict(original=taus, ascending=sorted(taus), descending=sorted(taus,reverse=True),
                  shuffle=random_order)
    bounds = {k:src.State(True) for k in data}
    for k,(y,gaps,_) in data.items():
        bounds[k].append(y,gaps,1,len(y))
    exposed = {t:{k for k,s in bounds.items() if s.low <= t < s.high} for t in taus}
    for name,choose in (("early",max),("late",min)):
        remaining = taus.copy()
        seen = set()
        orders[name] = []
        while remaining:
            t = choose(remaining,key=lambda t:len(exposed[t]-seen))
            orders[name].append(t)
            seen.update(exposed[t])
            remaining.remove(t)
    seqs = {}
    for name,order in orders.items():
        seqs[name,"cycles"] = order*3
        seqs[name,"blocks"] = [t for t in order for _ in range(3)]
    assert all(Counter(s)==Counter(taus*3) for s in seqs.values())
    return seqs


def prepare(root):
    spec = importlib.util.spec_from_file_location("r7",root/"portfolio/round7/SIEVE/run.py")
    r7 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r7)
    setup = r7.prepare(root)
    return (*setup,sequences(setup[3],setup[4][0][0][1]))


def schedule():
    for rep in REPS:
        cells = CELLS.copy()
        random.Random(80800+rep).shuffle(cells)
        for cell in cells:
            methods = ("HYc","ISc")
            if (rep+CELLS.index(cell))%2:
                methods = methods[::-1]
            for pos,m in enumerate(methods):
                yield *cell,rep,pos,m


def trial(setup,key,count=False):
    r6,r4,r3,src,streams,truth,seqs = setup
    u,order,mode,rep,pos,method = key
    seq = seqs[order,mode]
    size = 90//(u+1)
    first = set()
    seen = set()
    calls = integrated = misses = outputs = 0
    events = []
    state = src.State
    if count:
        class Meter(src.State):
            def exact(self):
                nonlocal calls,integrated
                assert self.pending
                calls += 1
                integrated += len(self.pending)
                first.add(self)
                return super().exact()
        state = Meter
    for i,(version,entries) in enumerate(streams[u]):
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        if not i:
            engine = r6.Search(r4.make(r3,entries,state,method[:2]),True)
        engine.extend(entries)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        assert not engine.cache
        events.append(["update" if i else "build",version,cpu,wall])
        if count:
            r4.invariant(engine.base)
        for q in range(i*size,(i+1)*size):
            tau = seq[q]
            if count:
                miss = tau not in engine.cache
                old = (len(first),calls,integrated)
                misses += miss
                seen.add(tau)
            w = time.perf_counter_ns()
            c = time.process_time_ns()
            ids = engine.query(tau)
            cpu = time.process_time_ns()-c
            wall = time.perf_counter_ns()-w
            expected,ties = truth[version][tau]
            assert ids == expected, (key,q,ids^expected)
            if count:
                outputs += len(ids)
                if not miss:
                    assert old == (len(first),calls,integrated)
                events.append(dict(updates=u,order=order,mode=mode,q=q+1,version=version,
                                   tau=str(tau),distinct=len(seen),misses=misses,outputs=outputs,
                                   new_ids=len(first)-old[0],unique_ids=len(first),
                                   refinements=calls,integrated=integrated))
            else:
                events.append(["query",version,cpu,wall,str(tau),len(ids),ties])
            del ids
        if count:
            r4.invariant(engine.base)
    if count:
        return [v for v in events if isinstance(v,dict)]
    return dict(key=key,events=events)


def workload(setup):
    rows = []
    for cell in CELLS:
        path = trial(setup,(*cell,0,0,"HYc"),True)
        if cell[0]==0:
            assert path[-1]["unique_ids"]==path[-1]["refinements"]==795
            assert path[-1]["integrated"]==3846
        rows.extend(path)
    return rows


def verify(setup,records,counts):
    assert [{k:str(v) for k,v in x.items()} for x in workload(setup)]==counts
    refs = {}
    for key,row in zip(schedule(),records,strict=True):
        assert tuple(row["key"])==key
        u,o,m,rep,_,method=key
        if rep==0:
            refs[u,o,m,method]=trial(setup,key)["events"]
        for a,b in zip(row["events"],refs[u,o,m,method],strict=True):
            assert min(a[2:4])>=0 and a[:2]+a[4:]==b[:2]+b[4:]
    print("Verified controls, IDs, ties, permutations, updates and work counts")


def path(events,col):
    build=events[0][col]
    update=query=0
    out=[]
    for e in events[1:]:
        if e[0]=="update":
            update+=e[col]
        else:
            query+=e[col]
            out.append((build,update,query,build+update+query))
    assert len(out)==90
    return out


def crossing(ds):
    if ds[0]>=0:
        return -1
    if ds[-1]<=0:
        return 0
    return 1+max(i for i,v in enumerate(ds) if v<=0)


def analyze(records,counts):
    raw={(u,o,m,r,k):row["events"] for row in records for u,o,m,r,_,k in [row["key"]]}
    assert len(raw)==len(records)==len(CELLS)*2*len(REPS)
    work={(int(x["updates"]),x["order"],x["mode"],int(x["q"])):x for x in counts}
    curves,summary=[],[]
    for (u,o,m),(clock,col) in product(CELLS,(("cpu",2),("wall",3))):
        pairs=[]
        for r in REPS:
            h,s=(path(raw[u,o,m,r,k],col) for k in ("HYc","ISc"))
            pairs.append([tuple(a-b for a,b in zip(x,y)) for x,y in zip(h,s)])
        build=median(x[0][0] for x in pairs)
        ds=[build]
        for j in range(90):
            b,v,t,d=(median(x[j][k] for x in pairs) for k in range(4))
            ds.append(d)
            curves.append(dict(updates=u,order=o,mode=m,clock=clock,q=j+1,
                               build=b/1e6,update=v/1e6,query=t/1e6,total=d/1e6))
        cross=crossing(ds)
        individual=[crossing([x[0][0]]+[v[3] for v in x]) for x in pairs]
        ends=[x[-1][3] for x in pairs]
        at=work[u,o,m,cross] if cross>0 else None
        summary.append(dict(updates=u,order=o,mode=m,clock=clock,build=build/1e6,
                            query=curves[-1]["query"],total=ds[-1]/1e6,
                            min_ms=min(ends)/1e6,max_ms=max(ends)/1e6,
                            sustained=cross,at_unique=at["unique_ids"] if at else "",
                            at_distinct=at["distinct"] if at else "",
                            initial_HY=sum(x>=0 for x in individual),crossed=sum(x>0 for x in individual),
                            HY_wins=sum(x<0 for x in ends)))
    return summary,curves


def save(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def diagnostics(rows,summary,traces):
    # Exploratory, complete series only. Keep the observed contrasts separate.
    cost = {(o,r,k):path(row["events"],3)[5][2]/1e6 for row in rows
            for u,o,m,r,_,k in [row["key"]] if u==0 and m=="cycles"}
    for left,right in (("early","late"),("descending","ascending")):
        d=[cost[left,r,"HYc"]-cost[left,r,"ISc"]-cost[right,r,"HYc"]+cost[right,r,"ISc"]
           for r in REPS]
        print("q6 query difference ms",left,right,median(d),min(d),max(d))
    common=median(r["build"] for r in summary if not r["updates"] and r["clock"]=="wall")
    print("Post hoc common build ms",common)
    for o in ORDERS:
        print(o,*(crossing([common]+[common+r["query"] for r in traces
              if not r["updates"] and r["clock"]=="wall" and r["order"]==o and r["mode"]==m])
              for m in ("cycles","blocks")))


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert [crossing(x) for x in ([-1,1,-1,2],[-1,1,0],[1,2],[-1,0,1])] == [3,0,-1,2]
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=HERE.parents[2])
    parser.add_argument("--archive",type=Path,default=HERE/"timing.jsonl")
    parser.add_argument("--work",type=Path,default=HERE/"work.csv")
    parser.add_argument("--measure",type=Path)
    parser.add_argument("--summary",type=Path)
    parser.add_argument("--curves",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    for path in (args.measure,args.summary,args.curves):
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
        if not args.work.exists():
            save(args.work,workload(setup))
        print(sys.version.split()[0],"wall",time.perf_counter()-start,"cpu",time.process_time(),
              "maxrss",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    with (args.measure or args.archive).open() as f:
        rows=[json.loads(line) for line in f]
    with args.work.open() as f:
        counts=list(csv.DictReader(f))
    if args.check:
        verify(setup,rows,counts)
    summary,traces=analyze(rows,counts)
    if args.summary:
        save(args.summary,summary)
    if args.curves:
        save(args.curves,traces)
    diagnostics(rows,summary,traces)
    print("updates order mode build query total sustained at_unique crossed initial_HY")
    for r in summary:
        if r["clock"]=="wall" and not r["updates"]:
            print(*(round(r[k],3) if isinstance(r[k],float) else r[k] for k in
                    ("updates","order","mode","build","query","total","sustained","at_unique","crossed","initial_HY")))


if __name__=="__main__":
    main()
