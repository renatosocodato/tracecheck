"""Compress a two-query policy by active blocks. All quantities use integer ticks."""
import csv
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent


def compress(U,W,Z,ts,rows,r):
    # W and Z are the ranges of the first measurement and its complement.
    # rows[p][y] counts worst remaining undecided statements if y follows bin p.
    m=len(ts)
    by_side={}
    selections={}
    if r==m:
        return {p:0 for p in rows},1
    assert 0<r<m
    uniform=all(2*m*t==(2*j+1)*(W+Z) for j,t in enumerate(ts))
    center=min(rows,key=lambda x:abs(2*x-W+U))
    pivot=uniform and r==1 and W*m>=2*(W+Z)
    if pivot:
        assert W-2*U<=2*center<=W
    central={j for j in range(m-r) if max(center,0)<ts[j] and ts[j+r]<=min(W,center+U)+Z}
    # Assign all subsets of the central active block set to one anchor.
    for p in sorted(rows):
        active=[j for j in range(m-r)
                if max(p,0)<ts[j] and ts[j+r]<=min(W,p+U)+Z]
        if not active:
            continue
        left=p<=center if pivot else 2*p<=W-U
        if pivot and central.issuperset(active):
            key=('central',center)
        elif left:
            key=('left',active[0])
        else:
            key=('right',active[-1])
        by_side.setdefault(key,[]).append(p)
    for (side,j),group in by_side.items():
        anchor=center if side=='central' else (max(group) if side=='left' else min(group))
        best=min(range(len(rows[anchor])),key=rows[anchor].__getitem__)
        for p in group:
            assert all(y>r or x<=r for x,y in zip(rows[p],rows[anchor]))
            selections[p]=best
    default=next(iter(selections.values()),0)
    policy={p:selections.get(p,default) for p in rows}
    assert max(rows[p][y] for p,y in policy.items())==r
    groups=max(1,len(by_side))
    assert groups<=m-r+1
    if uniform and m>=5:
        assert groups<=m-1,(U,W,Z,ts,rows,r,center,by_side)
    return policy,groups


def risk(U,A,B,C,D,p,offset,ts):
    # Independent evaluation by all feasible second readings.
    worst=0
    for q in range(offset-U,B+C+1,U):
        lo=max(0,p-A,q-B)
        hi=min(C,p+U,q+U)
        if lo>hi:
            continue
        L=max(lo,p,q,p+q-hi)
        H=D+min(hi+A+B,p+U+B,q+U+A,p+q+2*U-lo)
        worst=max(worst,sum(L<t<=H for t in ts))
    return worst


def evaluate(U,W,Z,phase,ts,options):
    rows={p:[risk(U,W-C,Z-D,C,D,p,o,ts) for C,D,o in options]
          for p in range(phase-U,W+1,U)}
    r=max(min(row) for row in rows.values())
    policy,groups=compress(U,W,Z,ts,rows,r)
    return r,groups,len(set(policy.values())),rows,policy


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    rng=Random(601)
    records=[]
    for m in range(5,13):
        # Reconstruct the lower bound of round 5 at scale 10(m-1).
        U=10*(m-1)
        W=m*U+6
        Z=U+4
        ts=[(2*i+1)*(U+10)//2 for i in range(m)]
        options=[(0,0,(U//2-2-10*j)%U) for j in range(m-1)]
        r,g,n,rows,policy=evaluate(U,W,Z,U//2+3,ts,options)
        assert (r,g,n)==(1,m-1,m-1)
        for p,y in policy.items():
            records.append([m,p,U,r,g,n,y,' '.join(map(str,rows[p]))])
    save('tight.csv',['m','lower_tick','unit','cost','groups','used','choice','costs'],records)
    records=[]
    for m,kind in ((m,k) for m in (5,6,8,12) for k in ('uniform','irregular')):
        for trial in range(500):
            U=2*m
            total=U*rng.randint(2,20)
            W=rng.randint(0,total)
            Z=total-W
            ts=[(2*i+1)*total//(2*m) for i in range(m)]
            if kind=='irregular':
                ts=sorted(rng.sample(range(1,total),m))
            opts=[(rng.randint(0,W),rng.randint(0,Z),rng.randrange(U)) for _ in range(8)]
            phase=rng.randrange(U)
            r,g,n,rows,policy=evaluate(U,W,Z,phase,ts,opts)
            records.append([m,kind,trial,U,W,Z,phase,' '.join(map(str,ts)),
                            ' '.join('/'.join(map(str,t)) for t in opts),r,g,n,len(rows)])
    save('stress.csv',['m','kind','trial','unit','W','Z','phase','thresholds','options',
                       'cost','groups','used','readings'],records)


def save(name,fields,rows):
    with (HERE/name).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields)
        out.writerows(rows)


if __name__=='__main__':
    main()
