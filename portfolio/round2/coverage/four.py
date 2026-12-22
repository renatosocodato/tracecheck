"""LIMEN: matched window ablations, four gaps, two measurements. Times in half-seconds."""
from itertools import product, combinations
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOWS = ('A','B','C','D','AB','BC','CD')
CATALOGUES = ('full','AB','CD','BC','A','B','C','D')


def cells(x, phase):
    q = x-phase
    return range((q-1)//2, q//2+1)


def measurements(lo,hi,phase):
    # All endpoints are integral ticks. Consecutive windows are prefix differences.
    pairs = list(combinations(range(7),2))
    bounds = {p:{} for p in pairs}
    for v in product(*(range(a,b+1) for a,b in zip(lo,hi))):
        values = (*v, *(v[i]+v[i+1] for i in range(3)))
        readings = [cells(x,phase) for x in values]
        d = sum(v)
        for p in pairs:
            a,b = p
            table = bounds[p]
            for ij in product(readings[a],readings[b]):
                if ij not in table:
                    table[ij] = [d,d]
                else:
                    l,u = table[ij]
                    if d < l:
                        table[ij][0] = d
                    if d > u:
                        table[ij][1] = d
    return bounds


def risks(lo,hi,phase):
    thresholds = [10*sum(lo)+k*(sum(hi)-sum(lo)) for k in (1,3,5,7,9)]
    out = {w:{} for w in WINDOWS}
    for (a,b),table in measurements(lo,hi,phase).items():
        x,y = WINDOWS[a],WINDOWS[b]
        for (i,j),(l,u) in table.items():
            m = sum(10*l < t <= 10*u for t in thresholds)
            for w,h,z in ((x,i,y),(y,j,x)):
                r = out[w].setdefault(h,{})
                r[z] = max(r.get(z,0),m)
    return out


def optimize(cost,omit):
    names = [w for w in WINDOWS if w!=omit]
    fixed,adaptive = {},{}
    for a in names:
        rows = cost[a]
        other = [b for b in names if b!=a]
        assert all(set(r)==set(WINDOWS)-{a} for r in rows.values())
        for b in other:
            fixed[a,b] = max(r[b] for r in rows.values())
        adaptive[a] = max(min(r[b] for b in other) for r in rows.values())
    assert all(fixed[a,b]==fixed[b,a] for a,b in fixed)
    f = min(fixed.values())
    d = min(adaptive.values())
    assert f >= d
    return f,d


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    rows = []
    for ts in sorted(product((1,2),repeat=4),key=sum):
        for nodes in product((3,4),repeat=5):
            lo = [a+b-6 for a,b in zip(nodes,nodes[1:])]
            hi = [2*t for t in ts]
            for phase in (0,1):
                cost = risks(lo,hi,phase)
                row = dict(times=''.join(map(str,ts)),nodes=''.join(map(str,nodes)),phase=phase/2)
                for name in CATALOGUES:
                    f,d = optimize(cost,name)
                    row['fixed_'+name] = f
                    row['adaptive_'+name] = d
                if lo==hi:
                    assert row['fixed_full']==0
                rows.append(row)
    assert len(rows)==1024
    with (HERE/'four.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for name in CATALOGUES:
        print(name,[sum(r['fixed_'+name]>r['adaptive_'+name] for r in rows if r['phase']==p)
                    for p in (0,0.5)])


if __name__=='__main__':
    main()
