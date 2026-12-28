"""Fixed m,H and a programmable time lattice. Standard library only."""
import argparse
import csv
import time
from bisect import bisect_right
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent


def cases():
    for n in range(1,7):
        a=8*n+17
        for d in (1,2,100):
            for k in [*range(1,a+1),2*a,4*a]:
                for variant in ('nodes','all'):
                    for tie in ('down','up'):
                        yield n,d,k,variant,tie
                yield n,d,k,'aligned','exact'


def design(n,d,k,variant,tie):
    # Units of 1/(a*d*k) seconds. One time tick has a units.
    a=8*n+17
    unit=a*d*k
    H=(n-1)*unit+a*k
    if variant=='aligned':
        durations=[H-(2*n+3)*a,(n+3)*a]+[a]*n
        origin=(n+2)*a
        W=durations[0]-a
        edges=[0]+[(n+1)*a+i*unit for i in range(n)]+[W]
        ts=[x+(n+2+i+1)*a for i,x in enumerate(edges)]
        low=[a]*(n+2)
        offsets=[a]*(n+3)
    else:
        def snap(v):
            return a*((2*v+a-(tie=='down'))//(2*a))
        eps=2*(n+2)*k
        W=(n-1)*unit+2*eps
        origin=k+eps
        edges=[0]+[eps+i*unit for i in range(n)]+[W]
        ts=[x+(2*n+3)*k+2*(i+1)*k for i,x in enumerate(edges)]
        knots=[0,snap(W+k)]+[snap(H-i*2*k) for i in range(n,-1,-1)]
        durations=[y-x for x,y in zip(knots,knots[1:])]
        if variant=='all':
            origin=snap(origin)
            ts=list(map(snap,ts))
        low=[min(t,v) for t,v in zip(durations,[k]+[2*k]*(n+1))]
        offsets=[0]+[2*k]*(n+2)
    assert sum(durations)==H and len(ts)==n+2
    flags=[]
    if min(durations)<=0:
        flags.append('duration')
    if any(abs(x-y)>2*t for x,y,t in zip(offsets,offsets[1:],durations)):
        flags.append('speed')
    if len(set(ts))<len(ts):
        flags.append('duplicate')
    if min(ts)<0 or max(ts)>H:
        flags.append('outside')
    return unit,durations,low,origin,ts,flags


def tables(unit,hi,lo,origin,ts):
    # X is gap 0, Y_j sums gaps 1 through j.
    N=len(hi)
    def span(p,q):
        return sum(lo[p:q]),sum(hi[p:q])
    def cells(low,high):
        for i in range((low-origin-1)//unit,(high-origin)//unit+1):
            v=origin+i*unit
            yield max(v,low),min(v+unit,high)
    groups=[list(cells(*span(0,1)))]+[list(cells(*span(1,j+1))) for j in range(1,N)]
    costs=[[[None]*N for _ in g] for g in groups]
    for x,y in combinations(range(N),2):
        l,r=span(y+1,N)
        if x:
            m,M=span(x+1,y+1)
        for i,(a,b) in enumerate(groups[x]):
            for j,(c,e) in enumerate(groups[y]):
                if x==0:
                    low,high=a+c+l,b+e+r
                else:
                    v,w=max(c,a+m),min(e,b+M)
                    if v>w:
                        continue
                    low,high=lo[0]+v+l,hi[0]+w+r
                risk=bisect_right(ts,high)-bisect_right(ts,low)
                for row,z in ((costs[x][i],y),(costs[y][j],x)):
                    row[z]=max(row[z] or 0,risk)
    return costs


def optimize(costs):
    # For each root choose a smallest cover of its answers at the optimum.
    roots=[max(min(v for v in row if v is not None) for row in rows) for rows in costs]
    best=min(roots)
    winners=[]
    for x,rows in enumerate(costs):
        if roots[x]!=best:
            continue
        masks={0:()}
        for y in range(len(costs)):
            if x==y:
                continue
            cover=sum(1<<i for i,row in enumerate(rows) if row[y]<=best)
            for key,chosen in list(masks.items()):
                old=masks.get(key|cover)
                if old is None or len(old)>len(chosen)+1:
                    masks[key|cover]=chosen+(y,)
        winners.append((x,)+masks[(1<<len(rows))-1])
    winner=min(winners,key=lambda v:(len(v),v))
    return best,len(winner),roots,winner


def main(root):
    start=time.process_time()
    with (root/'portfolio/round9/horizon/cases.csv').open() as f:
        prior={(int(r['thresholds']),int(r['ticks_per_second'])):r for r in csv.DictReader(f)}
    rows=[]
    for params in cases():
        n,d,k,variant,tie=params
        unit,hi,lo,o,ts,flags=design(*params)
        row=dict(n=n,d=d,k=k,m=n+2,variant=variant,tie=tie,status='+'.join(flags) or 'ok',
                 optimum='',minimum='',survives=0,roots='',catalog='',X_cells='',flat_tail='')
        if not flags:
            costs=tables(unit,hi,lo,o,ts)
            opt,size,roots,chosen=optimize(costs)
            row.update(optimum=opt,minimum=size,survives=int(opt==1 and size==n+2),
                       roots=' '.join(map(str,roots)),catalog=' '.join(map(str,chosen)),
                       X_cells=len(costs[0]),flat_tail=int(lo[2:]==hi[2:]))
            if variant!='aligned' and k%(8*n+17)==0:
                assert prior[n+2,(8*n+17)*d]['roots']==row['roots']
        rows.append(row)
    with (HERE/'cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    phase=[]
    for n in range(1,7):
        a=8*n+17
        for d in (1,2,100):
            k=3*n+6
            unit,hi,lo,o,ts,flags=design(n,d,k,'aligned','exact')
            for j in (-8,-7,-1,0,1,3,4,5,7,8):
                opt,size,roots,chosen=optimize(tables(8*unit,[8*v for v in hi],
                    [8*v for v in lo],8*o+j*a,[8*t for t in ts]))
                phase.append(dict(n=n,d=d,k=k,shift_eighths=j,optimum=opt,minimum=size,
                                  roots=' '.join(map(str,roots))))
    with (HERE/'phase.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=phase[0],lineterminator='\n')
        w.writeheader()
        w.writerows(phase)
    print(len(rows),'rows, CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
