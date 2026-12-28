"""Parametric two-query minimax. All physical quantities in 1/480 second ticks."""
import argparse
import csv
import json
import time
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = 480


def build(case):
    n = len(case['times'])
    edges = []
    for k,t in enumerate(case['times']):
        lower = (sum(case['nodes'][k:k+2])-6)*S//2
        edges.extend([(k,k+1,t*S,0),(k+1,k,-lower,0)])
    windows = {}
    for w in case['catalog']:
        a = ord(w[0])-ord('A')
        b = a+len(w)
        windows[w] = [(i,[(a,b,(i+1)*S,1),(b,a,-i*S,-1)])
                      for i in range(-1,int(sum(case['times'][a:b]))+1)]
    models = []
    for x,y in combinations(windows,2):
        for (i,e),(j,h) in product(windows[x],windows[y]):
            adj = [[] for _ in range(n+1)]
            for a,b,v,m in edges+e+h:
                adj[a].append((b,v,m))
            lower,upper,cycles = {},{},{}
            def visit(start,k,seen,c,m):
                for b,v,s in adj[k]:
                    t,r = c+v,m+s
                    if b==start:
                        cycles[r] = min(cycles.get(r,10**9),t)
                    elif b not in seen:
                        if {start,b}=={0,n}:
                            group = lower if b==0 else upper
                            group[r] = min(group.get(r,10**9),t)
                        visit(start,b,seen|{b},t,r)
            for k in range(n+1):
                visit(k,k,{k},0,0)
            if all(c+max(0,m*S)>=0 for m,c in cycles.items()):
                models.append((x,y,i,j,tuple(cycles.items()),tuple(lower.items()),tuple(upper.items())))
    return models


def leaves(models,d):
    return [(x,y,i,j,-min(c+m*d for m,c in lo),min(c+m*d for m,c in hi))
            for x,y,i,j,cycles,lo,hi in models if all(c+m*d>=0 for m,c in cycles)]


def score(branches,ts):
    costs = {}
    pairs = {}
    for x,y,i,j,l,u in branches:
        m = sum(l<t<=u for t in ts)
        pairs[x,y] = max(pairs.get((x,y),0),m)
        for w,k,z in ((x,i,y),(y,j,x)):
            row = costs.setdefault(w,{}).setdefault(k,{})
            row[z] = max(row.get(z,0),m)
    f = min(pairs.values())
    roots = {x:max(min(r.values()) for r in rows.values()) for x,rows in costs.items()}
    a = min(roots.values())
    return f,a,' '.join(x for x in roots if roots[x]<f)


def margin(branches,ts):
    ends = sorted({v for *_,l,u in branches for v in (l,u)})
    options=[]
    for t in ts:
        options.append([(max(l-t,t-u,0),l,u) for l,u in zip(ends,ends[1:])
                        if l-t<=S//5 and t-u<=S//5])
    for r in sorted({v[0] for opts in options for v in opts}):
        best=None
        for combo in product(*[[v for v in opts if v[0]<=r] for opts in options]):
            if max(v[0] for v in combo)!=r:
                continue
            cell = [v[2] for v in combo]
            f,a,_ = score(branches,cell)
            if f==a:
                hit = all(t+r>l for t,(_,l,u) in zip(ts,combo))
                best = (r,hit,combo,f)
                if hit:
                    return best
        if best:
            return best
    raise AssertionError('margin exceeds search range')


def piece(n,d):
    # Closed-form compression of the exploratory enumeration, checked below.
    if n==3:
        if 240<=d<320:
            return 2,1,d-240,False,1
        if 320<=d<360:
            return 2,1,720-2*d,True,-2
        return 2,2,0,True,0
    if 216<=d<240:
        return 3,2,d-216,False,1
    if 240<=d<252:
        return 3,2,504-2*d,True,-2
    f = 2 if 108<=d<168 or 360<=d<420 else 3
    return f,f,0,True,0


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(root):
    start=time.process_time()
    cases=json.loads((root/'portfolio/round3/LIMEN/certificates.json').read_text())
    rows,summary,certs=[],[],[]
    for case in cases:
        models=build(case)
        n=len(case['times'])
        ts=[round(t*S) for t in case['thresholds']]
        assert all(t/S==v for t,v in zip(ts,case['thresholds']))
        previous=None
        for d in range(S):
            b=leaves(models,d)
            f,a,roots=score(b,ts)
            r,hit,combo,loss=margin(b,ts) if f>a else (0,True,None,f)
            ef,ea,er,eh,slope=piece(n,d)
            assert (f,a,r,hit)==(ef,ea,er,eh)
            if d==S//2:
                assert sorted(b)==sorted((x,y,i,j,l*S//2,u*S//2)
                                         for x,y,i,j,l,u in case['branches'])
                assert (f,a,r,hit)==(case['fixed'],case['adaptive'],
                                     round(S*case['radius_s']),case['loss_attained'])
            key=(f,a,roots,slope,r-slope*d,hit)
            if key!=previous:
                assert d%2==0
                summary.append(dict(gaps=n,left_tick=d,right_tick=S,fixed=f,adaptive=a,
                                    winning_first=roots,slope=slope,intercept_tick=r-slope*d,
                                    loss_attained=int(hit)))
                if previous is not None:
                    summary[-2]['right_tick']=d
                previous=key
            rows.append(dict(gaps=n,phase_tick=d,kind='open' if d%2 else 'point',
                             fixed=f,adaptive=a,gain=f-a,winning_first=roots,
                             radius_tick=r,loss_attained=int(hit),leaves=len(b)))
            if d in (0,108,168,216,240,252,320,360,420):
                certs.append(dict(gaps=n,phase_tick=d,threshold_ticks=ts,branches=b,
                                  loss_cell=combo,loss_cost=loss))
    assert len(rows)==960
    write('phase.csv',rows)
    write('pieces.csv',summary)
    (HERE/'certificates.json').write_text(json.dumps(certs,separators=(',',':'))+'\n')
    print('CPU seconds',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
