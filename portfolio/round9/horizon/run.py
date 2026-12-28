"""Fixed horizons. Exact integer ticks, with h equal to two ticks."""
import csv
from bisect import bisect_right
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
from string import ascii_uppercase

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('sensor', HERE.parents[1]/'round4/LIMEN/run.py')
sensor = module_from_spec(spec)
spec.loader.exec_module(sensor)


def check(n, denominator):
    unit = (8*n+17)*denominator
    e = 2*(n+2)
    origin = 1+e
    w = (n-1)*unit+2*e
    z = 2*(n+3)
    durations = [1+w, 2+z]+[2]*n
    minimum = 1+2*(n+1)
    assert sum(durations) == (n-1)*unit+unit//denominator
    edges = [0]+[e+i*unit for i in range(n)]+[w]
    ts = [x+2*(i+1) for i,x in enumerate(edges)]

    def cells(offset, width):
        for i in range(-1, (offset+width)//unit+1):
            p = origin+i*unit-offset
            if p <= width and p+unit >= 0:
                yield i, max(0,p), min(width,p+unit)

    # Window 0 reads x. Every other window j reads z plus j*h.
    readings = [list(cells(1,w))]+[list(cells(2*j,z)) for j in range(1,n+2)]
    roots = [{} for _ in readings]
    for a,b in combinations(range(len(readings)),2):
        for i,l,u in readings[a]:
            for j,v,t in readings[b]:
                if a == 0:
                    low, high = l+v, u+t
                elif max(l,v) <= min(u,t):
                    low, high = max(l,v), w+min(u,t)
                else:
                    continue
                cost = bisect_right(ts,high)-bisect_right(ts,low)
                for first,index,second in ((a,i,b),(b,j,a)):
                    row = roots[first].setdefault(index,{})
                    row[second] = max(row.get(second,0),cost)
    for choices,observed in zip(roots,readings):
        assert len(choices)==len(observed)
        assert all(len(row)==n+1 for row in choices.values())

    def risks(drop=None):
        return [max(min(v for k,v in row.items() if k!=drop) for row in choices.values())
                for j,choices in enumerate(roots) if j!=drop]

    full = risks()
    drops = [min(risks(j)) for j in range(n+2)]
    assert full[0]==1 and min(full[1:])>=2 and min(drops)>=2
    for i in range(n+1):
        assert [j for j,v in roots[0][i-1].items() if v<=1]==[n+1-i]

    if n<=6:
        sensor.S = unit
        names = ['A']+[ascii_uppercase[1:j+1] for j in range(1,n+2)]
        model = sensor.build(dict(times=[Fraction(d,unit) for d in durations],
                                  nodes=[3]+[3+Fraction(2,unit)]*(n+2),catalog=names))
        leaves = sensor.leaves(model,origin)
        thresholds = [minimum+t for t in ts]
        assert sensor.score(leaves,thresholds)==(2,1,'A')
        for name,cost in zip(names,drops):
            assert sensor.score([r for r in leaves if name not in r[:2]],thresholds)[1]==cost
    return [str(Fraction(sum(durations),unit)),unit,n+2,len(readings[0]),len(roots),
            ' '.join(map(str,full)), ' '.join(map(str,drops)), int(n<=6)]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    rows = [check(n,d) for n in range(1,33) for d in (100,2,1)]
    with (HERE/'cases.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('H ticks_per_second thresholds X_cells necessary roots removed prefix_check'.split())
        out.writerows(rows)
