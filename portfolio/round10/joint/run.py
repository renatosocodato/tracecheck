"""Enumerate adjacent X cells by direct box intersections, in integer ticks."""
import csv
from fractions import Fraction as F
import importlib.util
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def physical():
    spec = importlib.util.spec_from_file_location('sensor',HERE.parents[1]/'round4/LIMEN/run.py')
    sensor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sensor)
    rows = []
    for unit in (48,100,1000,10000):
        sensor.S = unit
        names = ['ABC','CD','CDEF']
        model = sensor.build(dict(times=[F(t,unit) for t in (2,14,6,16,2,2)],
                                  nodes=[3+F(2,unit)]*7,catalog=names))
        leaves = sensor.leaves(model,14)
        fixed,adaptive,first = sensor.score(leaves,[21,31])
        drops = [sensor.score([r for r in leaves if w not in r[:2]],[21,31])[1] for w in names]
        assert (fixed,adaptive,first,drops)==(2,1,'ABC',[2,2,2])
        rows.append((unit,F(42,unit),fixed,adaptive,first,*drops))
    return rows


def enumerate_pairs(unit,w,z,b):
    # For each possible Y, record which pairs remain unresolved.
    # An active pair on both sides must satisfy b < s < t <= b+z.
    pairs = list(combinations(range(b+1,b+z+1),2))
    directions = {pair:0 for pair in pairs}
    for c in range(w+1):
        a = w-c
        for y in range(z+1):
            # x_only, shared, y_only, outside are independent.
            # Group integer states by Y reading. For fixed cells the continuous
            # box extrema are integral by the consecutive-ones property.
            spans = [[(i+j,j+k,i+j+k) for i in range(a+1) for j in range(c+1)
                      if p<=i+j<=p+unit for k in range(y+1)] for p in (b-unit,b)]
            for phase in range(unit):
                risk = []
                for side in spans:
                    bounds = {}
                    for _,val,total in side:
                        q,r = divmod(val-phase,unit)
                        for index in ([q] if r else [q-1,q]):
                            low,high = bounds.get(index,(w+z,0))
                            bounds[index] = min(low,total), max(high,total+z-y)
                    risk.append({(s,t) for s,t in pairs if any(
                        lo<s and t<=hi for lo,hi in bounds.values())})
                for pair in risk[1]-risk[0]:
                    directions[pair] |= 1
                for pair in risk[0]-risk[1]:
                    directions[pair] |= 2
    both = [(s,t) for (s,t),d in directions.items() if d==3]
    assert all(t-s>max(b,w-b) for s,t in both)
    return (unit,w,z,b,len(pairs),sum(d==1 for d in directions.values()),
            sum(d==2 for d in directions.values()),len(both))


def save(file,header,rows):
    with (HERE/file).open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    save('two.csv','unit H fixed adaptive winning_first drop_X drop_Y1 drop_Y2',physical())
    rows = [enumerate_pairs(u,w,z,b) for u in (3,4,5) for w in range(1,9)
            for z in range(2,9) for b in range(w+1) if abs(2*b-w)<=u]
    save('central.csv','unit W Z boundary pairs left_only right_only both',rows)
    print(len(rows),sum(r[4] for r in rows),sum(r[-1] for r in rows))
