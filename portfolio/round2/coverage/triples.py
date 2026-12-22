"""Exploratory extension: every three-window catalogue on four gaps of 1–3 s."""
from itertools import product, combinations
import csv
import json
from time import process_time
from four import risks, HERE, WINDOWS, measurements

CAT = ('D','BC','CD')


def evaluate(cost, names):
    fixed, adaptive = {}, {}
    for w in names:
        rows = list(cost[w].values())
        x,y = [a for a in names if a!=w]
        for z in (x,y):
            key = "+".join(sorted([w,z]))
            worst = max(r[z] for r in rows)
            assert fixed.setdefault(key,worst) == worst
        adaptive[w] = max(min(r[x],r[y]) for r in rows)
    return fixed,adaptive


def verify_example():
    # Physical gaps 1,1,2,3. Nodes 3,3,3,3,4. One tick = 0.5 s.
    lo,hi = [0,0,0,1],[2,2,4,6]
    data = measurements(lo,hi,1)
    costs = risks(lo,hi,1)
    # Independent prefix difference constraints on continuous durations.
    leaves = []
    for x,y in combinations(CAT,2):
        a,b = WINDOWS.index(x),WINDOWS.index(y)
        assert a < b
        expected = {}
        for i,j in product(range(-1,6),repeat=2):
            d = [[0 if m==n else float("inf") for n in range(5)] for m in range(5)]
            for window,l,u in zip((*"ABCD",x,y),lo+[2*i+1,2*j+1],hi+[2*i+3,2*j+3]):
                s,e = "ABCD".index(window[0]),"ABCD".index(window[-1])+1
                d[s][e] = min(d[s][e],u)
                d[e][s] = min(d[e][s],-l)
            for k,m,n in product(range(5),repeat=3):
                d[m][n] = min(d[m][n],d[m][k]+d[k][n])
            if min(d[k][k] for k in range(5)) < 0:
                continue
            l,u = -d[4][0],d[0][4]
            expected[i,j] = [l,u]
            leaves.append(dict(first=x,second=y,i=i,j=j,L=l/2,U=u/2,
                               M=sum(10*l < t <= 10*u for t in (23,49,75,101,127))))
        assert expected==data[a,b]
    fixed,adaptive = evaluate(costs,CAT)
    assert set(fixed.values())=={3} and min(adaptive.values())==2
    for w in CAT:
        rows = costs[w]
        # Enumerate all mappings from a first answer to one remaining query.
        second = [x for x in CAT if x!=w]
        assert adaptive[w]==min(max(r[z] for r,z in zip(rows.values(),choices))
                                for choices in product(second,repeat=len(rows)))
    plan = {-1:"BC",0:"CD",1:"BC",2:"BC"}
    assert max(r["M"] for r in leaves if r["first"]=="D" and plan[r["i"]]==r["second"])==2
    return dict(times=[1,1,2,3], nodes=[3,3,3,3,4], phase=0.5, thresholds=[1.15,2.45,3.75,5.05,6.35],
                fixed=fixed,adaptive=adaptive,first="D",second=plan,leaves=leaves)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    start = process_time()
    rows = []
    for ts in sorted(product((1,2,3),repeat=4),key=sum):
        for nodes in product((3,4),repeat=5):
            lo = [a+b-6 for a,b in zip(nodes,nodes[1:])]
            hi = [2*t for t in ts]
            for phase in (0,1):
                cost = risks(lo,hi,phase)
                gains = []
                for cat in combinations(WINDOWS,3):
                    fixed,adaptive = evaluate(cost,cat)
                    f,a = min(fixed.values()),min(adaptive.values())
                    assert a<=f
                    if f>a:
                        gains.append(f'{"+".join(cat)}:{f}:{a}')
                rows.append([''.join(map(str,ts)),''.join(map(str,nodes)),phase/2,len(gains),' '.join(gains)])
    assert len(rows)==5184
    with (HERE/'triples.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['times','nodes','phase','wins','catalog_fixed_adaptive'])
        writer.writerows(rows)
    (HERE/'witness.json').write_text(json.dumps(verify_example(),indent=2)+'\n')
    print("wins",sum(r[3] for r in rows),"CPU",process_time()-start)


if __name__=="__main__":
    main()
