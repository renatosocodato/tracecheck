"""Recompute the construction from prefix constraints, independently of example.py."""
import csv
from fractions import Fraction as F
import importlib.util

from pathlib import Path
from string import ascii_uppercase

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('sensor',HERE.parents[1]/'round4/LIMEN/run.py')
sensor=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensor)


def check(m, extra):
    h=F(1,m-1)
    w=['A']+[ascii_uppercase[1:j+2] for j in range(m-1)]
    times=[m+11*h/10,1+7*h/5]+[h+extra]*(m-2)
    low=1+h/2
    tau=[low+(sum(times)-low)*F(2*i+1,2*m) for i in range(m)]
    phase=F(1,2)+4*h/5
    # Use integer ticks for all comparisons (including the displaced relative thresholds).
    S=20000*m*(m-1)
    sensor.S=S
    models=sensor.build(dict(times=times,nodes=[3]+[3+h]*m,catalog=w))
    branches=sensor.leaves(models,S*phase)
    ts=[t*S for t in tau]
    assert all(v.denominator==1 for v in ts)
    fixed,adaptive,roots=sensor.score(branches,ts)
    drops=[]
    for x in w:
        b=[r for r in branches if x not in r[:2]]
        drops.append(sensor.score(b,ts)[1])
    return dict(thresholds=m,extra_s=str(extra),fixed=fixed,adaptive=adaptive,
                best_after_removal=min(drops),without_A=drops[0],winning_first=roots)


if __name__=='__main__':
    rows=[check(m,extra) for m in range(4,13) for extra in (F(0),F(1,1000),F(1,100),F(1,20))]
    for r in rows:
        if r['extra_s'] in ('0','1/1000') or r['thresholds']==5:
            assert (r['fixed'],r['adaptive'],r['best_after_removal']) == (2,1,2)
    with (HERE/'family.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
