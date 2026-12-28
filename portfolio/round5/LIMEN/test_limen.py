"""Independent Floyd–Warshall and explicit enumeration of deterministic trees."""
import csv
import json
import unittest
from itertools import combinations,product
from pathlib import Path

HERE=Path(__file__).resolve().parent
CASES={3:([1,4,2],[0,0,0],['C','AB','BC'],[20,60,120,180,240]),
       4:([1,1,2,3],[0,0,0,20],['D','BC','CD'],[46,98,150,202,254])}


def direct(n,d):
    # Units of 1/80 s. Odd d denotes the interior of a stratum.
    times,lo,cat,ts=CASES[n]
    lo=[2*v for v in lo]
    ts=[2*v for v in ts]
    base=[[0 if a==b else 10000 for b in range(n+1)] for a in range(n+1)]
    for k,t in enumerate(times):
        base[k][k+1]=t*80
        base[k+1][k]=-lo[k]
    windows={}
    for w in cat:
        a='ABCD'.index(w[0])
        b=a+len(w)
        windows[w]=[(a,b,i) for i in range(-1,8)
                    if 80*i+d<=sum(times[a:b])*80 and 80*(i+1)+d>=sum(lo[a:b])]
    out={}
    for x,y in combinations(cat,2):
        for p,q in product(windows[x],windows[y]):
            m=[r[:] for r in base]
            for a,b,i in (p,q):
                m[a][b]=min(m[a][b],80*(i+1)+d)
                m[b][a]=min(m[b][a],-80*i-d)
            for k in range(n+1):
                for row in m:
                    for j in range(n+1):
                        row[j]=min(row[j],row[k]+m[k][j])
            if all(m[k][k]>=0 for k in range(n+1)):
                out[x,y,p[2],q[2]]=tuple(frozenset(v>=t for v in (-m[n][0],m[0][n])) for t in ts)
    return out


def exhaustive(tables):
    combined={}
    late={}
    for table in tables:
        for key,truth in table.items():
            previous=combined.get(key,truth)
            combined[key]=tuple(a|b for a,b in zip(previous,truth))
            late[key]=max(late.get(key,0),sum(len(s)==2 for s in truth))
    texts={k:''.join('?' if len(s)==2 else 'Y' if True in s else 'N' for s in v)
           for k,v in combined.items()}
    def solve(costs):
        fixed,adaptive=5,5
        for x in {z for key in costs for z in key[:2]}:
            r={}
            for (w,y,i,j),m in costs.items():
                if x==y:
                    w,y,i,j=y,w,j,i
                if x==w:
                    row=r.setdefault(i,{})
                    row[y]=max(row.get(y,0),m)
            ys=next(iter(r.values())).keys()
            fixed=min(fixed,*(max(row[y] for row in r.values()) for y in ys))
            adaptive=min(adaptive,min(max(row[y] for row,y in zip(r.values(),policy))
                                      for policy in product(ys,repeat=len(r))))
        return fixed,adaptive
    return solve(late),solve({k:v.count('?') for k,v in texts.items()}),texts,late


def expected(n,i,j):
    if n==3:
        return (2,1) if 40<=i<=j<60 else (2,2)
    if 18<=i<=j<28 or 60<=i<=j<70:
        return 2,2
    if 36<=i<=j<42:
        return 3,2
    return 3,3


class TestRobust(unittest.TestCase):
    def test_bounds(self):
        tables={n:[direct(n,d) for d in range(80)] for n in CASES}
        for n in CASES:
            for d,t in enumerate(tables[n]):
                self.assertEqual(exhaustive([t])[1],expected(n,d,d))
        for cert in json.loads((HERE/'examples.json').read_text()):
            n=cert['gaps']
            if '+' in cert['name']:
                continue
            i,j=cert['first'],cert['last']
            l,h,texts,late=exhaustive(tables[n][i:j+1])
            self.assertEqual(l,h)
            self.assertEqual(h,expected(n,i,j))
            c=cert['hidden']
            self.assertEqual({(x,y,p,q):(s,m) for x,y,p,q,s,m in c['leaves']},
                             {k:(s,late[k]) for k,s in texts.items()})
            for x,policy in c['policy'].items():
                reached=[s.count('?') for (w,y,i,j),s in texts.items()
                         if (w==x and policy[str(i)]==y) or (y==x and policy[str(j)]==w)]
                self.assertEqual(max(reached),c['roots'][x])
        for file in ('intervals.csv','two_strata.csv'):
            with (HERE/file).open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),6480 if file=='intervals.csv' else 6320)
            count=0
            for r in rows:
                n,i,j=map(int,(r['gaps'],r['first'],r['last']))
                oracle=tuple(max(expected(n,k,k)[p] for k in
                                 (range(i,j+1) if file=='intervals.csv' else (i,j))) for p in (0,1))
                robust=expected(n,i,j)
                self.assertEqual(tuple(int(r[k]) for k in
                    ('known_F','known_A','late_F','late_A','hidden_F','hidden_A')),
                    oracle+robust+robust)
                if oracle!=robust:
                    count+=1
                    self.assertEqual(exhaustive([tables[n][i],tables[n][j]])[:2],(robust,robust))
            self.assertEqual(count,0 if file=='intervals.csv' else 220)


if __name__=='__main__':
    unittest.main()
