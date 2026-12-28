"""Round 9: Python 3.12 standard library on Unix."""
import argparse
import csv
import importlib.util
import itertools
import json
import random
import resource
import sys
import time
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPS = range(8)
METHODS = ("HYc","ISc")


def controls(first,n,k):
    data = {}
    actual = set()
    for i in range(600):
        key = f"s{i:03}"
        outside = -1 if i < 75 else -2
        gaps = [6,6]+[2]*6+[1]*55
        switches = range(2) if k == 2 else range(2,8)
        y = [outside]
        for j in range(63):
            y.append((2 if y[-1]<0 else outside) if i<n and j in switches else y[-1])
        data[key] = (y,gaps,1)
        ref = first.reference(y,gaps)
        d = max(ref)-min(ref)
        assert d == (8 if i<75 else 6 if i<n else 0)
        assert first.bounds(y,gaps) == ((6,12) if i<n else (0,0))
        if d>6:
            actual.add(key)
    assert actual == {f"s{i:03}" for i in range(75)}
    return data,{6:actual},[6]


def matched(src,data,truth):
    # Bit masks allow exact union counts without enumerating every pair of triples.
    taus = sorted(src.TAUS)
    masks = dict.fromkeys(taus,0)
    weights = defaultdict(int)
    for i,(y,gaps,_) in enumerate(data.values()):
        s = src.State(True)
        s.append(y,gaps,1,len(y))
        weights[len(s.pending)] |= 1<<i
        for t in taus:
            if s.low <= t < s.high:
                masks[t] |= 1<<i
    groups = defaultdict(list)
    for a,b,c in itertools.combinations(taus,3):
        bits = masks[a]|masks[b]|masks[c]
        count = sum(k*(bits & v).bit_count() for k,v in weights.items())
        triple = (a,b,c)
        groups[bits.bit_count(),sum(len(truth[t]) for t in triple)].append((count,triple))
    pairs = [(-(y-x),s,t) for g in groups.values() for (x,s),(y,t) in itertools.combinations(sorted(g),2) if x<y]
    return min(pairs)[1:] if pairs else ()


def prepare(root):
    spec = importlib.util.spec_from_file_location("r8",root/"portfolio/round8/SIEVE/run.py")
    r8 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r8)
    r6,r4,r3,src,streams,refs,seqs = r8.prepare(root)
    first = src.load(root)
    tasks = {f"n{n}k{k}":controls(first,n,k) for n,k in itertools.product((150,450),(2,6))}
    data = streams[0][0][1]
    truth = {t:ids for t,(ids,_) in refs[5].items()}
    triples = matched(src,data,truth)
    print("Selected triples",[[str(t) for t in seq] for seq in triples],flush=True)
    for label,seq in zip(("low","high"),triples):
        tasks[label+"_asc"] = data,truth,list(seq)
        tasks[label+"_desc"] = data,truth,list(reversed(seq))
    for name in r8.ORDERS:
        tasks[name] = data,truth,seqs[name,"cycles"]
    return r6,r4,r3,src,tasks


def schedule(tasks):
    for rep in REPS:
        names = list(tasks)
        random.Random(90900+rep).shuffle(names)
        for name in names:
            methods = METHODS if (rep+list(tasks).index(name))%2==0 else METHODS[::-1]
            for pos,method in enumerate(methods):
                yield name,rep,pos,method


def trial(setup,key,meter=False):
    r6,r4,r3,src,tasks = setup
    name,rep,pos,method = key
    data,truth,seq = tasks[name]
    calls = integrated = outputs = 0
    state = src.State
    if meter:
        class Meter(src.State):
            def exact(self):
                nonlocal calls,integrated
                assert self.pending
                calls += 1
                integrated += len(self.pending)
                return super().exact()
        state = Meter
    w = time.perf_counter_ns()
    c = time.process_time_ns()
    engine = r6.Search(r4.make(r3,data,state,method[:2]),True)
    engine.extend(data)
    cpu = time.process_time_ns()-c
    wall = time.perf_counter_ns()-w
    build = [cpu,wall]
    events = []
    for q,t in enumerate(seq,1):
        w = time.perf_counter_ns()
        c = time.process_time_ns()
        ids = engine.query(t)
        cpu = time.process_time_ns()-c
        wall = time.perf_counter_ns()-w
        assert ids == truth[t], (key,q,t,ids^truth[t])
        outputs += len(ids)
        if meter:
            events.append(dict(name=name,q=q,tau=str(t),evaluations=calls,transitions=integrated,
                               returned=len(ids),outputs=outputs))
        else:
            events.append([cpu,wall,str(t),len(ids)])
        del ids
    if meter:
        r4.invariant(engine.base)
        return events
    return dict(key=key,build=build,events=events)


def work(setup):
    counts = {name:trial(setup,(name,0,0,"HYc"),True) for name in setup[-1]}
    for name,rows in counts.items():
        end = rows[-1]
        if name.startswith("n"):
            n,k = map(int,name[1:].split("k"))
            assert (end["evaluations"],end["transitions"],end["outputs"])==(n,n*k,75)
        elif len(rows)==90:
            assert (end["evaluations"],end["transitions"],end["outputs"])==(795,3846,23922)
    if "low_asc" in counts:
        for field in ("evaluations","outputs","transitions"):
            vals = [counts[v+"_"+o][-1][field] for v in ("low","high") for o in ("asc","desc")]
            assert vals[0]==vals[1] and vals[2]==vals[3]
            assert vals[0]<vals[2] if field=="transitions" else vals[0]==vals[2]
    return [r for rows in counts.values() for r in rows]


def verify(setup,records,counts):
    assert [{k:str(v) for k,v in r.items()} for r in work(setup)]==counts
    for key,row in zip(schedule(setup[-1]),records,strict=True):
        assert tuple(row["key"])==key and min(row["build"])>=0
        data,truth,seq = setup[-1][key[0]]
        if not key[1]:
            trial(setup,key)
        for t,e in zip(seq,row["events"],strict=True):
            assert e[2:]==[str(t),len(truth[t])] and min(e[:2])>=0
    print("Verified identities, controls, counts, schedules and order reversals")


def analyze(rows):
    raw = {(n,r,m):v for v in rows for n,r,_,m in [v["key"]]}
    assert len(raw)==len(rows)
    names = list(dict.fromkeys(n for n,_,_ in raw))
    summary,pairs,contrasts = [],[],[]
    for clock,col in (("cpu",0),("wall",1)):
        d = {}
        for n in names:
            count = len(raw[n,0,"HYc"]["events"])
            for q in ([1,6,30,90] if count==90 else [count]):
                for r in REPS:
                    vals = []
                    for m in METHODS:
                        row = raw[n,r,m]
                        b = row["build"][col]
                        t = sum(e[col] for e in row["events"][:q])
                        vals.append((b,t,b+t))
                    delta = [(a-b)/1e6 for a,b in zip(*vals)]
                    d[n,q,r] = delta
                    pairs.append(dict(name=n,clock=clock,q=q,rep=r,build=delta[0],query=delta[1],
                                      total=delta[2],HY_ms=vals[0][2]/1e6,IS_ms=vals[1][2]/1e6))
                s = [d[n,q,r] for r in REPS]
                totals = [v[2] for v in s]
                summary.append(dict(name=n,clock=clock,q=q,build=median(v[0] for v in s),
                                    query=median(v[1] for v in s),total=median(totals),
                                    min_ms=min(totals),max_ms=max(totals),HY_wins=sum(x<0 for x in totals)))
        comparisons = [("transition150","n150k6","n150k2",1,600),
                       ("transition450","n450k6","n450k2",1,1800),
                       ("evaluation900","n450k2","n150k6",1,300)]
        if "low_asc" in names:
            comparisons += [("matched_"+o,"high_"+o,"low_"+o,3,1) for o in ("asc","desc")]
            comparisons += [("order_"+v,v+"_desc",v+"_asc",3,1) for v in ("low","high")]
        for label,a,b,q,divisor in comparisons:
            for j,phase in enumerate(("build","query","total")):
                x = [(d[a,q,r][j]-d[b,q,r][j])*1000/divisor for r in REPS]
                contrasts.append(dict(contrast=label,clock=clock,phase=phase,divisor=divisor,
                                      median_us=median(x),min_us=min(x),max_us=max(x),positive=sum(v>0 for v in x)))
    return summary,pairs,contrasts


def save(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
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
        soft,hard=resource.getrlimit(resource.RLIMIT_CPU)
        resource.setrlimit(resource.RLIMIT_CPU,(min(v for v in (150,soft,hard) if v>=0),hard))
        start=time.perf_counter()
        setup=prepare(args.root.resolve())
    files=("summary.csv","pairs.csv","contrasts.csv")
    if args.measure:
        counts=work(setup)
        records=[trial(setup,key) for key in schedule(setup[-1])]
        base.mkdir()
        save(base/"work.csv",counts)
        with (base/"timing.jsonl").open("x") as f:
            for row in records:
                print(json.dumps(row,separators=(",",":")),file=f)
        for path,table in zip(files,analyze(records)):
            save(base/path,table)
        print(sys.version.split()[0],"wall",time.perf_counter()-start,"cpu",time.process_time(),
              "maxrss",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    with (base/"timing.jsonl").open() as f:
        rows=[json.loads(line) for line in f]
    if args.check:
        with (base/"work.csv").open() as f:
            verify(setup,rows,list(csv.DictReader(f)))
    for path,table in zip(files,analyze(rows)):
        with (base/path).open() as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in table]
    print("Validated queries per measurement",sum(len(r["events"]) for r in rows))
    for r in table:
        if r["phase"]=="query":
            print(r["clock"],r["contrast"],round(r["median_us"],3),r["positive"])


if __name__=="__main__":
    main()
