"""Exact two-query development test. Integer ticks of 0.5 s internally."""
import csv
import json
import time
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WINDOWS = ('A', 'B', 'C', 'AB', 'BC')
ZERO = (0, 0)


def bins(x, phase=0):
    x -= phase
    # Both closed cells are legal at a grid line, including zero.
    return range((x - 1) // 2, x // 2 + 1)


def score(lo, hi, thresholds):
    return hi - lo, sum(10 * lo < t <= 10 * hi for t in thresholds)


def worst(x, y):
    return max(x[0], y[0]), max(x[1], y[1])


def observations(lower, upper, phase):
    # Prefix difference constraints have integral vertices in ticks.
    grid = product(*(range(l, u + 1) for l, u in zip(lower, upper)))
    tables = {w: {} for w in WINDOWS}
    pairs = list(combinations(WINDOWS, 2))
    for a, b, c in grid:
        point = (a + b + c, a, b, c)
        answers = dict(zip(WINDOWS, (bins(v, phase) for v in (a, b, c, a+b, b+c))))
        for x, y in pairs:
            for i in answers[x]:
                row = tables[x].setdefault(i, {}).setdefault(y, {})
                for j in answers[y]:
                    if j not in row:
                        row[j] = [point, point]
                        tables[y].setdefault(j, {}).setdefault(x, {})[i] = row[j]
                    else:
                        edge = row[j]
                        if point < edge[0]:
                            edge[0] = point
                        if point > edge[1]:
                            edge[1] = point
    return tables


def verify_bounds(lower, upper, tables, phase):
    """Independent shortest-path check, including impossible cell pairs."""
    for x, y in combinations(WINDOWS, 2):
        def span(w):
            return 'ABC'.index(w[0]), 'ABC'.index(w[-1])+1

        def cells(w):
            a, b = span(w)
            return range((sum(lower[a:b])-phase-1)//2, (sum(upper[a:b])-phase)//2+1)

        for i, j in product(cells(x), cells(y)):
            d = [[0 if a == b else 1000 for b in range(4)] for a in range(4)]
            for w, lo, hi in zip(('A','B','C',x,y), lower+[2*i+phase,2*j+phase], upper+[2*i+2+phase,2*j+2+phase]):
                a,b = span(w)
                d[a][b] = min(d[a][b], hi)
                d[b][a] = min(d[b][a], -lo)
            for k in range(4):
                for a in range(4):
                    for b in range(4):
                        d[a][b] = min(d[a][b], d[a][k]+d[k][b])
            leaf = tables[x][i][y].get(j)
            if any(d[a][a] < 0 for a in range(4)):
                assert leaf is None
            else:
                assert leaf and (leaf[0][0], leaf[1][0]) == (-d[3][0], d[0][3])


def solve(times, nodes, phase=0):
    lower = [x+y-6 for x, y in zip(nodes, nodes[1:])]
    upper = [2*t for t in times]
    l, u = sum(lower), sum(upper)
    thresholds = [10*l + p*(u-l) for p in (1, 3, 5, 7, 9)]
    tables = observations(lower, upper, phase)
    verify_bounds(lower, upper, tables, phase)
    policies = {}
    greedy = []
    fixed = {}
    for first, rows in tables.items():
        states = {ZERO: (1, ())}
        fixed_scores = {y: ZERO for y in WINDOWS if y != first}
        immediate = final = 0
        for i, row in sorted(rows.items()):
            costs = {}
            first_lo, first_hi = u, l
            for y, leaves in row.items():
                cost = ZERO
                for low, high in leaves.values():
                    first_lo, first_hi = min(first_lo, low[0]), max(first_hi, high[0])
                    cost = worst(cost, score(low[0], high[0], thresholds))
                costs[y] = cost
                fixed_scores[y] = worst(fixed_scores[y], cost)
            immediate = max(immediate, score(first_lo, first_hi, thresholds)[1])
            final = max(final, min(c[1] for c in costs.values()))
            # Merge only identical pairs of running maxima. Keep multiplicity.
            updated = {}
            for old, (n, choices) in states.items():
                for y, cost in costs.items():
                    key = worst(old, cost)
                    count, example = updated.get(key, (0, choices + ((i, y),)))
                    updated[key] = count+n, example
            states = updated
        assert sum(n for n, _ in states.values()) == 4**len(rows)
        greedy.append((immediate, final))
        for y, cost in fixed_scores.items():
            key = tuple(sorted((first, y)))
            assert fixed.setdefault(key, cost) == cost
        for key, (n, choices) in states.items():
            count, example = policies.get(key, (0, (first, choices)))
            policies[key] = count+n, example
    assert len(fixed) == 10 and set(fixed.values()) <= policies.keys()
    w, at_w = min(policies)
    m, at_m = min((m, w) for w, m in policies)
    inversion = next(((x, y) for x, y in combinations(sorted(policies), 2)
                      if x[0] < y[0] and x[1] > y[1]), None)
    if at_w > m:
        inversion = ((w, at_w), (at_m, m))
    result = dict(times=''.join(map(str, times)), nodes=''.join(map(str, nodes)),
                  L=l/2, U=u/2, policies=sum(n for n, _ in policies.values()),
                  W_min=w/2, M_at_W=at_w, M_worst_at_W=max(b for a,b in policies if a == w),
                  M_min=m, W_at_M=at_m/2, M_fixed=min(b for a,b in fixed.values()),
                  fixed_joint=int((w, m) in fixed.values()), M_greedy=min(greedy)[1], inversion=int(bool(inversion)),
                  conflict=int(at_w > m),
                  scores=' '.join(f'{a/2}:{b}:{policies[a,b][0]}' for a,b in sorted(policies)))
    assert m <= min(result['M_fixed'], result['M_greedy'])
    return result, inversion, policies, tables, thresholds


def path(times, nodes, point):
    """Emit piecewise linear knots in seconds. Independently integrate segments."""
    knots = [(0, nodes[0])]
    for t, x, y, d in zip(times, nodes, nodes[1:], point[1:]):
        start = knots[-1][0]
        left, right = (x-3)/2, (y-3)/2
        outside = t - d/2
        turns = [(start+left, 3), (start+left+outside/2, 3-outside),
                 (start+left+outside, 3), (start+t-right, 3), (start+t, y)]
        duration = 0
        for end, value in turns:
            now, z = knots[-1]
            dt = end-now
            assert abs(value-z) <= 2*dt and max(z,value) <= 6
            assert not min(z,value) < 3 < max(z,value)
            duration += dt if min(z,value) >= 3 else 0
            if dt:
                knots.append((end, value))
        assert duration == d/2 and knots[-1] == (start+t, y)
    assert sum(point[1:]) == point[0]
    return knots


def certificate(times, nodes, solved, targets, phase=0):
    result, _, policies, tables, thresholds = solved
    examples = []
    for key in targets:
        first, choices = policies[key][1]
        leaves = []
        check = ZERO
        for i, y in choices:
            for j, (low, high) in sorted(tables[first][i][y].items()):
                cost = score(low[0], high[0], thresholds)
                check = worst(check, cost)
                for p in (low, high):
                    for window, cell in ((first, i), (y, j)):
                        s = sum(p['ABC'.index(letter)+1] for letter in window)
                        assert 2*cell+phase <= s <= 2*cell+2+phase
                leaves.append(dict(i=i, second=y, j=j, L=low[0]/2, U=high[0]/2,
                                   M=cost[1], low=path(times,nodes,low), high=path(times,nodes,high)))
        assert check == key
        examples.append(dict(first=first, W=key[0]/2, M=key[1], leaves=leaves))
    return dict(case=result, thresholds=[t/20 for t in thresholds], examples=examples)


def tests():
    assert list(bins(0)) == [-1,0] and list(bins(3)) == [1]
    assert score(2,4,[20,30,40,41]) == (2,2)
    assert solve((1,1,1),(4,4,4,4))[0]['W_min'] == 0
    # Independent exhaustive enumeration of all actions for a small tree.
    row, _, policies, tables, thresholds = solve((1,1,1),(3,3,3,3))
    counts = dict.fromkeys(policies, 0)
    for rows in tables.values():
        for actions in product(*(r.keys() for r in rows.values())):
            costs = [score(a[0], b[0], thresholds) for r,y in zip(rows.values(),actions)
                     for a,b in r[y].values()]
            counts[tuple(map(max, zip(*costs)))] += 1
    assert counts == {k:v[0] for k,v in policies.items()}
    assert row['policies'] == 3*4**3 + 2*4**4


def main(phase=0):
    prefix = "shifted_" if phase else ""
    if not __debug__:
        raise RuntimeError("Run without -O to retain certificate checks")
    start = time.process_time()
    tests()
    rows, examples = [], {}
    for times in sorted(product(range(1,5), repeat=3), key=sum):
        for nodes in product((3,4), repeat=4):
            if time.process_time()-start >= 58:
                raise TimeoutError('Incomplete enumeration')
            solved = solve(times, nodes, phase)
            row, pair, policies, _, _ = solved
            rows.append(row)
            for name in ('inversion', 'conflict'):
                if row[name] and name not in examples:
                    examples[name] = certificate(times, nodes, solved, pair, phase)
            if row['M_worst_at_W'] > row['M_at_W'] and 'tie' not in examples:
                examples['tie'] = certificate(times, nodes, solved,
                    [min(policies), (min(policies)[0], row['M_worst_at_W'])], phase)
    assert len(rows) == 1024
    with (ROOT/(prefix+'cases.csv')).open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (ROOT/(prefix+'certificates.json')).write_text(json.dumps(examples, separators=(',',':'))+'\n',encoding='utf8')
    for key, value in examples.items():
        print(key, value['case'], [(x['first'],x['W'],x['M']) for x in value['examples']])
    print('CPU seconds', time.process_time()-start)


if __name__ == '__main__':
    main()
    main(1)
