"""Five-window construction. Time in units of 1/40 s."""
from itertools import combinations, product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
WINDOWS = ('A','B','BC','BCD','BCDE')


def solve(scale=1):
    # A and B have variable residence. C, D, E are completely in band.
    unit=40*scale
    delta=28*scale
    thresholds=[v*scale for v in (70,120,170,220,270)]
    pairs=list(combinations(WINDOWS,2))
    bounds={p:{} for p in pairs}
    for a,b in product(range(5*scale,211*scale+1),range(10*scale,54*scale+1)):
        total=a+b+30*scale
        readings={}
        for w in WINDOWS:
            v=a if w=='A' else b+(len(w)-1)*10*scale
            i,r=divmod(v-delta,unit)
            readings[w]=(i,) if r else (i-1,i)
        for x,y in pairs:
            for ij in product(readings[x],readings[y]):
                lo,hi=bounds[x,y].get(ij,(total,total))
                bounds[x,y][ij]=min(lo,total),max(hi,total)
    costs={x:{} for x in WINDOWS}
    for (x,y),table in bounds.items():
        for (i,j),(l,u) in table.items():
            m=sum(l<t<=u for t in thresholds)
            for w,h,z in ((x,i,y),(y,j,x)):
                row=costs[w].setdefault(h,{})
                row[z]=max(row.get(z,0),m)
    scores={}
    for n in range(2,6):
        for cat in combinations(WINDOWS,n):
            fixed=min(max(r[y] for r in costs[x].values()) for x,y in combinations(cat,2))
            roots={x:max(min(r[y] for y in cat if y!=x) for r in costs[x].values()) for x in cat}
            scores['+'.join(cat)]=[fixed,min(roots.values()),roots]
    return dict(costs=costs,scores=scores)


if __name__=='__main__':
    data=solve()
    print(data['costs']['A'])
    print(list(data['scores'].items())[-6:])
    assert data==solve(2)
    assert len(data['scores'])==26
    assert all(v[1]==(1 if k.count('+')==4 else v[0]) for k,v in data['scores'].items())
    (HERE/'example.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
