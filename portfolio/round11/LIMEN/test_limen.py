"""Independent prefix distances and direct subset search in sixteenths of a tick."""
import csv
import time
import unittest
from itertools import combinations,product
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def physical(g,s):
    nodes,hi,ts=([int(x) for x in g[k].split()] for k in ('nodes','times','ts'))
    q=int(g['Q'])
    unit=16*q
    N=len(hi)
    origin=16*int(g['phi'])+s
    base=[[0 if x==y else 1000*unit for y in range(N+1)] for x in range(N+1)]
    windows=[]
    for i,t in enumerate(hi):
        p,r=nodes[i:i+2]
        assert abs(p-r)<=2*t
        low=min(16*t,8*(p+r),8*(6*q-p-r))
        assert i<2 or low==16*t
        base[i][i+1]=16*t
        base[i+1][i]=-low
    for i in range(N):
        a,b=(0,1) if i==0 else (1,i+1)
        l=-sum(base[j+1][j] for j in range(a,b))
        u=sum(base[j][j+1] for j in range(a,b))
        windows.append([(a,b,j) for j in range(-2,N+1)
                        if origin+j*unit<=u and origin+(j+1)*unit>=l])
    out={}
    for x,y in combinations(range(N),2):
        for p,r in product(windows[x],windows[y]):
            m=[row[:] for row in base]
            for a,b,i in (p,r):
                m[a][b]=min(m[a][b],origin+(i+1)*unit)
                m[b][a]=min(m[b][a],-origin-i*unit)
            for k in range(N+1):
                for row in m:
                    if row[k]>100*unit:
                        continue
                    for j,v in enumerate(m[k]):
                        if row[k]+v<row[j]:
                            row[j]=row[k]+v
            if all(m[j][j]>=0 for j in range(N+1)):
                out[x,y,p[2],r[2]]=tuple(frozenset(v>=16*t for v in (-m[N][0],m[0][N])) for t in ts)
    return out


def matrix(data,N):
    rows=[{} for _ in range(N)]
    for (x,y,i,j),bits in data.items():
        m=sum(len(s)>1 for s in bits)
        for a,b,k in ((x,y,i),(y,x,j)):
            r=rows[a].setdefault(k,{})
            r[b]=max(m,r.get(b,0))
    return rows


def verify(tables,r):
    N=len(tables[0])
    def score(table,x,cat):
        return max(min(row[y] for y in cat if y!=x) for row in table[x].values())
    def worst(cat):
        return max(min(score(t,x,cat) for x in cat) for t in tables)
    goal=int(r['cost'])
    assert worst(range(N))==goal
    assert worst(tuple(map(int,r['catalog'].split())))==goal
    # A catalogue reaches the target if its chosen root can cover every row.
    constraints=[[[sum(1<<y for y,v in row.items() if v<=goal) for row in root]
                  for root in (d.values() for d in t)] for t in tables]
    for k in range(2,int(r['size'])):
        for cat in combinations(range(N),k):
            mask=sum(1<<x for x in cat)
            assert not all(any(all(mask&c for c in t[x]) for x in cat) for t in constraints)
    assert [worst([x for x in range(N) if x!=y]) for y in range(N)]==list(map(int,r['removed'].split()))


class Domain(unittest.TestCase):
    def test_domain(self):
        results={(r['n'],r['d'],r['mode'],r['regime']):r for r in read('results.csv')}
        self.assertEqual(len(results),504)
        for g in read('instances.csv'):
            N=int(g['n'])+2
            key=(g['n'],g['d'],g['mode'])
            data=[physical(g,s) for s in range(-4,5)]
            for j in (1,3,5,7):
                self.assertEqual(data[j],data[2 if j<4 else 6])
            tables=[matrix(d,N) for d in data[::2]]
            for j,t in enumerate(tables):
                r=results[key+(str(j-2),)]
                verify([t],r)
            verify(tables,results[key+('known',)])
            union={}
            for d in data:
                for k,v in d.items():
                    union[k]=tuple(a|b for a,b in zip(union.get(k,v),v))
            verify([matrix(union,N)],results[key+('hidden',)])
            if g['mode'] in ('constant','variable'):
                for (x,y,i,j),bits in union.items():
                    if x==0 and y==N-2-i:
                        self.assertLessEqual(sum(len(s)>1 for s in bits),1)
                self.assertEqual(int(results[key+('hidden',)]['size']),N)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    start=time.process_time()
    result=unittest.main(exit=False).result
    print('CPU',time.process_time()-start)
    raise SystemExit(not result.wasSuccessful())
