"""Exact threshold geometry for the two published LIMEN witnesses."""
import argparse
import csv
import json
import time
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import factorial, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_cases(root):
    folder = root/'portfolio/round2'
    three = json.loads((folder/'LIMEN/certificates.json').read_text())['sensitivity']
    four = json.loads((folder/'coverage/witness.json').read_text())
    four['catalog'] = ['D','BC','CD']
    for case in (three,four):
        assert case.get('origin',case.get('phase')) == 0.5
        case['ticks'] = [round(t*20) for t in case['thresholds']]
        assert all(t/20 == s for t,s in zip(case['ticks'],case['thresholds']))
    with (folder/'coverage/perturb.csv').open() as f:
        prior = list(csv.DictReader(f))
    return (three,four),prior


def leaves(case):
    # Half-second units. All constraints are integral prefix differences.
    nodes, times, cat = case['nodes'], case['times'], case['catalog']
    ranges = [range(x+y-6,2*t+1) for x,y,t in zip(nodes,nodes[1:],times)]
    pairs = {pair:{} for pair in combinations(cat,2)}
    for p in product(*ranges):
        totals = {w:sum(p['ABCD'.index(z)] for z in w) for w in cat}
        replies = {w:range((s-2)//2,(s-1)//2+1) for w,s in totals.items()}
        for (x,y),table in pairs.items():
            for i,j in product(replies[x],replies[y]):
                a,b = table.get((i,j),(sum(p),sum(p)))
                table[i,j] = min(a,sum(p)),max(b,sum(p))
    return [(x,y,i,j,l,u) for (x,y),table in pairs.items()
            for (i,j),(l,u) in sorted(table.items())]


def matrix_scores(cat, branches, ts):
    costs = {x:{} for x in cat}
    for x,y,i,j,l,u in branches:
        m = sum(l<t<=u for t in ts)
        for w,r,z in ((x,i,y),(y,j,x)):
            row = costs[w].setdefault(r,{})
            row[z] = max(row.get(z,0),m)
    fixed = min(max(row[y] for row in costs[x].values()) for x,y in combinations(cat,2))
    adaptive = min(max(min(row.values()) for row in rows.values()) for rows in costs.values())
    return fixed,adaptive


def geometry(cat, branches, ts, f):
    # A branch blocks k decisions iff its interval contains a consecutive k-block.
    # Encode dangerous responses by bit masks. Index -1 is the lowest response.
    def masks(k):
        danger = {x:{y:0 for y in cat if y!=x} for x in cat}
        for x,y,i,j,l,u in branches:
            for a,b in zip(ts,ts[k-1:]):
                if l<a and b<=u:
                    danger[x][y] |= 1<<(i+1)
                    danger[y][x] |= 1<<(j+1)
                    break
        return danger
    if not f:
        return 0,[],{}
    d = masks(f)
    assert all(v for row in d.values() for v in row.values())
    if f<5:
        assert any(not v for row in masks(f+1).values() for v in row.values())
    roots = [x for x,(a,b) in ((x,tuple(row.values())) for x,row in d.items()) if not a&b]
    m = f
    while m and any(not (a & b) for a,b in (row.values() for row in d.values())):
        m -= 1
        if m:
            d = masks(m)
    return m,roots,masks(f) if roots else d


def distance(ticks, cell):
    # Distances in twentieths, relative to the strictly ordered domain.
    r = max(max(10*b-10-t,t-10*b,0) for t,b in zip(ticks,cell))
    attained = all(t+r>10*b-10 for t,b in zip(ticks,cell))
    return r,attained


def encode(ticks):
    return tuple((t+9)//10 for t in ticks)


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dominance(cat,branches):
    # A containing interval always leaves at least as many claims unresolved.
    proofs = {}
    for x in cat:
        def oriented(y):
            return [(i if w==x else j,l,u) for w,z,i,j,l,u in branches
                    if {w,z}=={x,y} and l<u]
        for y in cat:
            if y==x:
                continue
            z = next(w for w in cat if w not in (x,y))
            matches = []
            for i,l,u in oriented(y):
                larger = next(((a,b) for j,a,b in oriented(z)
                               if j==i and a<=l and b>=u),None)
                if larger is None:
                    break
                matches.append([i,l,u,*larger])
            else:
                proofs[x] = dict(prefer=y,other=z,inclusions=matches)
    return proofs


def solve(case,prior,rows,checks):
    cat, ticks = case['catalog'],case['ticks']
    branches = leaves(case)
    n = len(case['times'])
    lo = min(b[-2] for b in branches)
    hi = max(b[-1] for b in branches)
    proofs = dominance(cat,branches)
    results, losses, volume = {}, [], Counter()
    for cell in combinations_with_replacement(range(lo+1,hi+1),5):
        f,a = matrix_scores(cat,branches,cell)
        m,roots,danger = geometry(cat,branches,cell,f)
        assert not set(roots).intersection(proofs)
        assert a==m and bool(roots)==(a<f)
        r,hit = distance(ticks,cell)
        weight = factorial(5)//prod(factorial(k) for k in Counter(cell).values())
        volume[f-a] += weight
        if f==a:
            losses.append((r,not hit,cell))
        results[cell] = (f,a)
        rows.append(dict(gaps=n,upper_half_ticks=' '.join(map(str,cell)),fixed=f,adaptive=a,
                         gain=f-a,winning_first=' '.join(roots),weight=weight,
                         distance_s=r/20,attained=int(hit)))
    assert sum(volume.values())==(hi-lo)**5
    for old in prior:
        if int(old['gaps'])!=n:
            continue
        change = list(map(int,old['changes_in_tenths'].split()))
        cell = encode([t+2*c for t,c in zip(ticks,change)])
        f,a = results[cell]
        assert (f,a,f-a)==tuple(int(old[k]) for k in ('fixed','adaptive','gain'))
        checks.append(dict(**old,upper_half_ticks=' '.join(map(str,cell))))
    center = encode(ticks)
    f,a = results[center]
    _,roots,masks = geometry(cat,branches,center,f)
    r,opened,closest = min(losses)
    # First failing cell for each single-coordinate displacement in either direction.
    axes = []
    for j in range(5):
        for sign in (-1,1):
            candidates = []
            for b in range(lo+1,hi+1):
                cell = center[:j]+(b,)+center[j+1:]
                if cell not in results or (b-center[j])*sign<=0:
                    continue
                if results[cell][0]!=results[cell][1]:
                    continue
                left = max(10*b-10,ticks[j-1] if j else 10*lo)
                right = min(10*b,ticks[j+1] if j<4 else 10*hi+1)
                if left<right:
                    candidates.append((abs((left if sign>0 else right)-ticks[j]),b))
            if candidates:
                delta,b = min(candidates)
                axes.append(dict(index=j+1,sign=sign,distance_s=delta/20,
                                 attained=sign<0,loss_bin=b))
    return dict(times=case['times'],nodes=case['nodes'],catalog=cat,thresholds=case['thresholds'],
                dominance=proofs,center=center,fixed=f,adaptive=a,winning_first=roots,
                danger={x:{y:[i-1 for i in range(v.bit_length()) if v>>i&1]
                           for y,v in row.items()} for x,row in masks.items()},
                radius_s=r/20,loss_attained=not opened,nearest_loss=closest,
                nearest_scores=results[closest],axes=axes,volume_weights=dict(volume),
                branches=branches)


def main():
    start = time.process_time()
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    cases,prior = read_cases(parser.parse_args().root)
    rows,checks = [],[]
    certs = [solve(c,prior,rows,checks) for c in cases]
    assert len(checks)==486 and len(rows)==14756
    write('regions.csv',rows)
    write('replay.csv',checks)
    (HERE/'certificates.json').write_text(json.dumps(certs,indent=2)+'\n')
    for cert in certs:
        print(len(cert['times']),cert['radius_s'],cert['volume_weights'],list(cert['dominance']))
    print('CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
