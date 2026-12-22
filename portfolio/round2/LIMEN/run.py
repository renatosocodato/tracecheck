"""LIMEN: exact minimax comparison at depth two."""
import argparse
import csv
import importlib.util
import json
import time
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALL = ('A','B','C','AB','BC')
CATS = [c for n in range(2,6) for c in combinations(ALL,n)]


def coverage(cat):
    return int({'A','BC'} <= set(cat)) + int({'AB','C'} <= set(cat))


def matrices(tables, ts):
    return {x:{i:{y:max(sum(10*a[0] < t <= 10*b[0] for t in ts)
                         for a,b in leaves.values())
                  for y,leaves in row.items()} for i,row in sorted(rows.items())}
            for x,rows in tables.items()}


def evaluate(matrix, cat):
    # For each root, compare its best constant response to its best decision tree.
    roots = {}
    for x in cat:
        ys = [y for y in cat if y != x]
        rows = list(matrix[x].values())
        a = max(min(row[y] for y in ys) for row in rows)
        f = min(max(row[y] for row in rows) for y in ys)
        assert a <= f
        roots[x] = (a,f)
    a = min(v[0] for v in roots.values())
    f = min(v[1] for v in roots.values())
    return a, f, roots


def check(matrix, cat, a, f):
    # Independent feasibility at successive integer budgets of unresolved claims.
    for k in range(6):
        adaptive, fixed = False, False
        for x in cat:
            good = [{y for y in cat if y != x and r[y] <= k}
                    for r in matrix[x].values()]
            adaptive |= all(good)
            fixed |= bool(set.intersection(*good))
        assert (adaptive, fixed) == (a <= k, f <= k)
        if fixed:
            break


def certificate(base, times, nodes, phase, cat, tables, ts, matrix):
    a,f,roots = evaluate(matrix,cat)
    first = next(x for x in cat if roots[x][0] == a)
    policy = {i:min((y for y in cat if y != first), key=row.get)
              for i,row in matrix[first].items()}

    def leaf(x,i,y,j):
        low,high = tables[x][i][y][j]
        for p in (low,high):
            for w,k in ((x,i),(y,j)):
                s = sum(p['ABC'.index(z)+1] for z in w)
                assert phase+2*k <= s <= phase+2*k+2
        return dict(x=x,i=i,y=y,j=j,L=low[0]/2,U=high[0]/2,
                    M=base.score(low[0],high[0],ts)[1],
                    low=base.path(times,nodes,low),high=base.path(times,nodes,high))

    branches = [leaf(first,i,y,j) for i,y in policy.items() for j in tables[first][i][y]]
    assert max(b['M'] for b in branches) == a
    fixed = []
    for x,y in combinations(cat,2):
        i = max(matrix[x],key=lambda i:matrix[x][i][y])
        worst = max((leaf(x,i,y,j) for j in tables[x][i][y]),key=lambda v:v['M'])
        assert worst['M'] == max(r[x] for r in matrix[y].values())
        fixed.append(worst)
    assert min(b['M'] for b in fixed) == f
    # Direct enumeration of all deterministic policies for the reported examples.
    exhaustive = {}
    for x in cat:
        rows = list(matrix[x].values())
        ys = [y for y in cat if y != x]
        exhaustive[x] = min(max(row[y] for row,y in zip(rows,actions))
                            for actions in product(ys,repeat=len(rows)))
        assert exhaustive[x] == roots[x][0]
    return dict(times=times,nodes=nodes,origin=phase/2,catalog=cat,
                thresholds=[t/20 for t in ts],adaptive=a,fixed=f,
                roots=roots,first=first,policy=policy,branches=branches,
                fixed_worst=fixed, costs={x:{i:{y:r[y] for y in cat if y!=x}
                for i,r in matrix[x].items()} for x in cat})


def sensitivity(base, start):
    # Post hoc: keep the first local witness, vary only the threshold set.
    times, nodes, phase = (1,4,2), (3,3,3,3), 1
    lower, upper = [0]*3, [2,8,4]
    tables = base.observations(lower,upper,phase)
    base.verify_bounds(lower,upper,tables,phase)
    records, examples = [], {}
    for ts in combinations(range(10,141,10),5):
        if time.process_time()-start > 115:
            raise TimeoutError('Incomplete sensitivity analysis')
        matrix = matrices(tables,ts)
        for cat in CATS:
            a,f,_ = evaluate(matrix,cat)
            check(matrix,cat,a,f)
            records.append(dict(thresholds=' '.join(str(t/20) for t in ts),
                                catalog='+'.join(cat),covers=coverage(cat),
                                adaptive=a,fixed=f,gain=f-a))
            if a < f and 'sensitivity' not in examples:
                examples['sensitivity'] = certificate(base,times,nodes,phase,cat,tables,ts,matrix)
    assert len(records) == 2002*26 and examples
    with (HERE/'sensitivity.csv').open('w',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    print(Counter((r['catalog'],r['gain']) for r in records if r['gain']))
    return examples


def main():
    start = time.process_time()
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    directory = parser.parse_args().root/'portfolio/runs/LIMEN'
    spec = importlib.util.spec_from_file_location('round_one',directory/'run.py')
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    assert base.WINDOWS == ALL and len(CATS) == 26
    rows, certs = [], {}
    for phase in (0,1):
        with (directory/('shifted_cases.csv' if phase else 'cases.csv')).open() as stream:
            prior = {(r['times'],r['nodes']):int(r['M_min']) for r in csv.DictReader(stream)}
        assert len(prior) == 1024
        for times in sorted(product(range(1,5),repeat=3),key=sum):
            for nodes in product((3,4),repeat=4):
                if time.process_time()-start > 115:
                    raise TimeoutError('Incomplete run')
                lower = [x+y-6 for x,y in zip(nodes,nodes[1:])]
                upper = [2*t for t in times]
                l,u = sum(lower),sum(upper)
                ts = [10*l+p*(u-l) for p in (1,3,5,7,9)]
                tables = base.observations(lower,upper,phase)
                base.verify_bounds(lower,upper,tables,phase)
                matrix = matrices(tables,ts)
                case = (''.join(map(str,times)),''.join(map(str,nodes)))
                for cat in CATS:
                    a,f,roots = evaluate(matrix,cat)
                    check(matrix,cat,a,f)
                    if cat == ALL:
                        assert a == f == prior[case]
                    local = sum(v[0] < v[1] for v in roots.values())
                    rows.append(dict(times=case[0],nodes=case[1],origin=phase/2,
                        catalog='+'.join(cat),size=len(cat),covers=coverage(cat),
                        adaptive=a,fixed=f,gain=f-a,local=local,
                        roots=' '.join(f'{x}:{b}:{c}' for x,(b,c) in roots.items())))
                    for key,condition in [('gain',f>a),('local',local and f==a)]:
                        if condition and key not in certs:
                            certs[key] = certificate(base,times,nodes,phase,cat,tables,ts,matrix)
    assert len(rows)==53248
    with (HERE/'cases.csv').open('w',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    certs.update(sensitivity(base,start))
    (HERE/'certificates.json').write_text(json.dumps(certs,indent=2)+'\n')
    print(Counter((r['origin'],r['covers'],r['gain'],bool(r['local'])) for r in rows))
    for k,v in certs.items():
        print(k,{x:y for x,y in v.items() if x not in ('branches','fixed_worst')})
    print('CPU',time.process_time()-start)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
