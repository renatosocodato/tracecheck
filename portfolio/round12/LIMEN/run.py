"""Variable continuations at +/- one quarter tick. No external dependencies."""
import argparse
import csv
import importlib.util
import time
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (HERE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def unit_case(n,d,k,phi,z):
    q=k*d
    return dict(n=n,d=d,k=k,Q=q,phi=phi,mode='control',
                nodes=[0,0,0]+[2*(i%2) for i in range(1,n+1)],
                times=[(n-1)*q+k-n-z,z]+[1]*n,
                ts=[n+1]+[n+phi+i*q+i+2 for i in range(n)])


def merge(parts):
    union={}
    for table in parts:
        for key,(l,u) in table.items():
            a,b=union.get(key,(l,u))
            union[key]=min(a,l),max(b,u)
    return union


def evaluate(base,g):
    parts=[base.leaves(g,s) for s in range(-2,3)]
    known=[base.risks(g,t) for t in parts]
    hidden=base.risks(g,merge(parts))
    def root(t,x):
        return max(min(r.values()) for r in t[x].values())
    def choices(t):
        return ' '.join(''.join(str(y) for y,m in sorted(r.items()) if m<=1) or '-'
                        for _,r in sorted(t[0].items()))
    before=base.evaluate(known)
    after=base.evaluate([hidden])
    return dict(n=g['n'],d=g['d'],mode=g['mode'],k=g['k'],m=len(g['ts']),
                X_known=max(root(t,0) for t in known),X_hidden=root(hidden,0),
                free_known=before['cost'],free_hidden=after['cost'],
                size_known=before['size'],size_hidden=after['size'],
                removed_known=before['removed'],negative=choices(known[0]),
                nominal=choices(known[2]),positive=choices(known[-1]),hidden=choices(hidden))


def scan(base,n,k):
    # Bit j encodes the jth ordered selection of distinct physical thresholds.
    hi=n*k
    candidates=list(combinations(range(n+1,hi+1),n+2))
    if not candidates:
        return []
    bits=[bytearray((len(candidates)+7)//8) for _ in range(hi+1)]
    for j,ts in enumerate(candidates):
        for t in ts:
            bits[t][j//8]|=1<<(j%8)
    bits=[int.from_bytes(b,'little') for b in bits]
    allsets=(1<<len(candidates))-1
    cache={}
    def safe(l,u):
        key=l//8,u//8
        if key not in cache:
            once=bad=0
            for b in bits[key[0]+1:key[1]+1]:
                bad|=once&b
                once|=b
            cache[key]=allsets^bad
        return cache[key]
    def roots(table):
        masks=[{} for _ in range(n+2)]
        for (x,y,i,j),(l,u) in table.items():
            ok=safe(l,u)
            for a,b,r in ((x,y,i),(y,x,j)):
                row=masks[a].setdefault(r,{})
                row[b]=row.get(b,allsets)&ok
        def win(x,drop=None):
            result=allsets
            for row in masks[x].values():
                allowed=0
                for y,val in row.items():
                    if y!=drop:
                        allowed|=val
                result&=allowed
            return result
        def free(drop=None):
            out=0
            for x in range(n+2):
                if x!=drop:
                    out|=win(x,drop)
            return out
        return [win(0),free()]+[free(z) for z in range(n+2)]
    rows=[]
    for phi in range(n+1,k):
        for z in range(phi+1,k-n-phi):
            g=unit_case(n,1,k,phi,z)
            parts=[base.leaves(g,s) for s in range(-2,3)]
            known=[allsets]*(n+4)
            for t in parts:
                known=[a&b for a,b in zip(known,roots(t))]
            hidden=roots(merge(parts))
            def essential(vals):
                ok=vals[1]
                for v in vals[2:]:
                    ok&=~v
                return ok
            assert not hidden[1]&~known[1]
            rows.append(dict(n=n,k=k,phi=phi,Z=z,sets=len(candidates),
                             X_known=known[0].bit_count(),X_hidden=hidden[0].bit_count(),
                             free_known=known[1].bit_count(),free_hidden=hidden[1].bit_count(),
                             known_only=(known[1]&~hidden[1]).bit_count(),
                             essential_known=essential(known).bit_count(),
                             essential_hidden=essential(hidden).bit_count()))
    return rows


def main(root):
    start=time.process_time()
    folder=root/'portfolio/round11/LIMEN'
    spec=importlib.util.spec_from_file_location('r11',folder/'run.py')
    base=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    rows=[]
    for row in read(folder/'instances.csv'):
        g={k:(list(map(int,v.split())) if k in ('times','nodes','ts') else v if k=='mode' else int(v))
           for k,v in row.items()}
        rows.append(evaluate(base,g))
    for n in range(2,7):
        for d in (1,2,100):
            rows.append(evaluate(base,unit_case(n,d,3*n+4,n+1,n+2)))
    search=[r for n in (1,2) for k in range(1,6*n+5) for r in scan(base,n,k)]
    write('policies.csv',rows)
    write('search.csv',search)
    print('CPU',time.process_time()-start)
    for n in (1,2):
        print(n,{key:sum(r[key] for r in search if r['n']==n) for key in list(search[0])[4:]})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
