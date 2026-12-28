"""Direct continuous extrema via integer vertices. No cut formula is used."""
import csv
from itertools import product
from pathlib import Path


def spans(unit,w,z,b,c,d,phase):
    # c is the overlap, d the exterior. Without d the total is i+j+k.
    cells=[{} for _ in range(4)]
    for i,j,k in product(range(w-c+1),range(c+1),range(z-d+1)):
        x=i+j
        y=j+k
        total=x+k
        p,r=divmod(x-b,unit)
        q,t=divmod(y-phase,unit)
        for a in ((p-1,p) if r==0 else (p,)):
            if not -2<=a<=1:
                continue
            for index in ((q-1,q) if t==0 else (q,)):
                row=cells[a+2]
                lo,hi=row.get(index,(w+z,0))
                row[index]=min(lo,total),max(hi,total+d)
    return [list(row.values()) for row in cells]


def unresolved(row,s,t):
    return any(lo<s and t<=hi for lo,hi in row)


def check(unit,w,z,b):
    # Last earlier cell and first later cell, when present.
    totals=[[0,0,0] for _ in range(2)]
    for c,d,f in product(range(w+1),range(z+1),range(unit)):
        prev,left,right,nxt=spans(unit,w,z,b,c,d,f)
        for s in range(b+1,b+z):
            for t in range(s+1,b+z+1):
                a=unresolved(left,s,t)
                h=unresolved(right,s,t)
                if a==h:
                    continue
                # A nonempty earlier block ends no later than b-unit, or
                # the next threshold exceeds b+unit+z on the other side.
                if not a and prev and b>unit and s<=b-unit+z:
                    bad=unresolved(prev,b-unit,s)
                elif not h and nxt and w>b+unit and t>b+unit:
                    bad=unresolved(nxt,t,b+unit+z+1)
                else:
                    continue
                count=totals[int(a)]
                count[0]+=1
                count[1]+=t-s==2*unit
                count[2]+=bad
                assert not bad or t-s>2*unit
    return totals


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    rows=[]
    for unit in (2,3,4):
        for w in range(unit+2,unit+5):
            for b in range(1,w):
                if abs(2*b-w)>unit or max(b,w-b)<=unit:
                    continue
                for z in (2*unit+1,2*unit+2,2*unit+3):
                    for label,counts in zip(('left','right'),check(unit,w,z,b)):
                        if counts[0]:
                            rows.append([unit,w,z,b,label,*counts])
    with Path(__file__).with_name('neighbors.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('unit W Z boundary side tested equality non_reusable'.split())
        out.writerows(rows)
    print([sum(r[i] for r in rows) for i in (-3,-2,-1)])
