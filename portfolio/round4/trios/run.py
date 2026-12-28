"""Validate the candidate catalogues by enumerating the original interval box."""
import json
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def solve(line, scale=1):
    trial, k, times, nodes, phase, *rest = line.split()
    nodes = list(map(int, nodes))
    lo = [a+b-6 for a,b in zip(nodes, nodes[1:])]
    hi = [2*int(t) for t in times]
    tau = list(map(int, rest[:5]))
    windows = rest[5:]
    phase = int(phase)
    assert tau == [10*sum(lo)+j*(sum(hi)-sum(lo)) for j in (1,3,5,7,9)]
    pairs = list(combinations(windows, 2))
    bounds = {p:{} for p in pairs}
    for v in product(*(range(a*scale, b*scale+1) for a,b in zip(lo,hi))):
        total = sum(v)
        readings = {}
        for w in windows:
            q = sum(v[ord(c)-65] for c in w)-phase*scale
            i, rem = divmod(q, 2*scale)
            readings[w] = (i,) if rem else (i-1,i)
        for x,y in pairs:
            table = bounds[x,y]
            for ij in product(readings[x],readings[y]):
                a,b = table.get(ij,(total,total))
                table[ij] = min(total,a),max(total,b)
    costs = {x:{} for x in windows}
    for (x,y), table in bounds.items():
        for (i,j),(a,b) in table.items():
            assert a%scale == b%scale == 0
            risk = sum(10*a < t*scale <= 10*b for t in tau)
            for w,h,z in ((x,i,y),(y,j,x)):
                row = costs[w].setdefault(h,{})
                row[z] = max(row.get(z,0), risk)
    results = {}
    for size in (2,3,4):
        for cat in combinations(windows,size):
            f = min(max(r[y] for r in costs[x].values()) for x,y in combinations(cat,2))
            by_root = {x:max(min(r[y] for y in cat if y!=x) for r in costs[x].values())
                       for x in cat}
            a = min(by_root.values())
            assert (a < int(k)) == (size == 4) and f >= int(k)
            results['+'.join(cat)] = dict(fixed=f,adaptive=a,by_root=by_root)
    return dict(trial=int(trial), times_s=times, nodes=nodes, origin_s=phase/2,
                thresholds_s=[t/20 for t in tau], costs=costs, results=results)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    data = []
    for line in (HERE/'hits.txt').read_text().splitlines():
        case = solve(line)
        assert case == solve(line,2)
        data.append(case)
        print(case['trial'],[(c,d['fixed'],d['adaptive']) for c,d in case['results'].items()
                             if c.count('+')>=2])
    grid = []
    for line in (HERE/'grid.txt').read_text().splitlines():
        gaps, length, record = line.split(' ',2)
        assert (gaps,length) == ('5','3')
        case = solve(record)
        assert case == solve(record,2)
        for cat,r in case['results'].items():
            if cat.count('+') >= 2:
                assert r['fixed'] == 3 and r['adaptive'] == 5-cat.count('+')
        grid.append(case)
    assert len({c['trial'] for c in grid}) == len(grid) == 20
    data = dict(search=data,grid=grid)
    (HERE/'certificates.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
