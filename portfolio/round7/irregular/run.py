"""One physical catalogue, all 57 subcatalogues, exact endpoints and perturbations."""
import csv
import json
from itertools import combinations
from pathlib import Path
from string import ascii_uppercase
from fractions import Fraction as F
import importlib.util

HERE=Path(__file__).resolve().parent
S=600
NAMES=['ABCDE','BCDEFG','EFGH','EFGHIJK','CDEFGHI','DEFGHIJ']
WIDTH=[11,2,1,4,12,14,13,1,0,0,0,3]
THRESHOLDS=[100*(12+t)-50 for t in (8,22,41,54,61)]


def leaves(width,delta):
    windows={w:{ascii_uppercase.index(k) for k in w} for w in NAMES}
    for x,y in combinations(NAMES,2):
        a,b,c,d=(sum(width[k] for k in part) for part in
            (windows[x]-windows[y],windows[y]-windows[x],windows[x]&windows[y],
             set(range(12))-windows[x]-windows[y]))
        for i in range(-1,15):
            p=S*i+delta-100*len(x)
            for j in range(-1,15):
                q=S*j+delta-100*len(y)
                lo=max(0,p-a,q-b)
                hi=min(c,p+S,q+S)
                if lo>hi:
                    continue
                l=max(lo,p,q,p+q-hi)
                u=d+min(hi+a+b,p+S+b,q+S+a,p+q+2*S-lo)
                yield x,y,i,j,l+1200,u+1200


def score(branches,tau):
    rows={x:{} for x in NAMES}
    for x,y,i,j,l,u in branches:
        cost=sum(l<t<=u for t in tau)
        for w,h,z in ((x,i,y),(y,j,x)):
            row=rows[w].setdefault(h,{})
            row[z]=max(row.get(z,0),cost)
    result=[]
    for n in range(2,7):
        for cat in combinations(NAMES,n):
            roots={x:max(min(r[y] for y in cat if x!=y) for r in rows[x].values()) for x in cat}
            fixed=min(max(r[y] for r in rows[x].values()) for x,y in combinations(cat,2))
            result.append(dict(catalog='+'.join(cat),fixed=fixed,adaptive=min(roots.values()),roots=roots))
    return rows,result


def independent(width,delta,branches):
    spec=importlib.util.spec_from_file_location('sensor',HERE.parents[1]/'round4/LIMEN/run.py')
    sensor=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sensor)
    sensor.S=S
    case=dict(times=[F(v+100,S) for v in width],nodes=[F(19,6)]*13,catalog=NAMES)
    ref=sensor.leaves(sensor.build(case),delta)
    assert sorted(ref)==sorted(branches)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    records=[]
    width0=[v*100 for v in WIDTH]
    with (HERE/'phase.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['design','delta','fixed','adaptive','best_reduced','min_windows'])
        for delta in range(600):
            branches=list(leaves(width0,delta))
            for design,tau in [('irregular',THRESHOLDS),('uniform',[1200+610*j for j in (1,3,5,7,9)])]:
                _,res=score(branches,tau)
                a=res[-1]['adaptive']
                n=min(1+r['catalog'].count('+') for r in res if r['adaptive']==a)
                out.writerow([design,delta,res[-1]['fixed'],a,min(r['adaptive'] for r in res[:-1]),n])
                assert (n==6)==(design=='irregular' and 175<=delta<225)
                assert (a==1)==(design=='irregular' and (125<=delta<150 or 175<=delta<225))

    for extra in (0,1,5,10,20,50,100):
        width=[x*100 if x else extra for x in WIDTH]
        for delta in (150,175,190,199,200,201,210,225,250):
            branches=list(leaves(width,delta))
            rows,res=score(branches,THRESHOLDS)
            if delta==200 and extra in (0,1,10):
                independent(width,delta,branches)
            full=res[-1]
            best=min(r['adaptive'] for r in res if r!=full)
            records.append([extra,delta,full['fixed'],full['adaptive'],best])
            if not extra and delta==200:
                assert len(res)==57 and (full['fixed'],full['adaptive'],best)==(2,1,2)
                assert all(r['adaptive']==2 for r in res if r['catalog'].count('+')==4)
                assert min(abs(z-t) for *_,l,u in branches for z in (l,u) for t in THRESHOLDS)==50
                data=dict(ticks_per_second=S,delta=delta,widths=width,thresholds=THRESHOLDS,
                          costs=rows,scores=res,branches=branches)
                (HERE/'certificate.json').write_text(json.dumps(data,indent=2)+'\n')
                print(len(branches),rows[NAMES[0]],full)
    with (HERE/'sensitivity.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['extra_ticks','origin_ticks','fixed','adaptive','best_reduced'])
        out.writerows(records)


if __name__=='__main__':
    main()
