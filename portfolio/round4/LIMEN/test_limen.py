"""Independent integer Floyd-Warshall, explicit policies and closed cubes."""
import csv
import json
import unittest
from itertools import product,combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent
CASES={3:([1,4,2],[0,0,0],['C','AB','BC'],[240,720,1440,2160,2880]),
       4:([1,1,2,3],[0,0,0,240],['D','BC','CD'],[552,1176,1800,2424,3048])}


def direct(n,d):
    times,lo,cat,_=CASES[n]
    base=[[0 if a==b else 100000 for b in range(n+1)] for a in range(n+1)]
    for k,t in enumerate(times):
        base[k][k+1]=t*480
        base[k+1][k]=-lo[k]
    windows={}
    for w in cat:
        a='ABCD'.index(w[0])
        b=a+len(w)
        windows[w]=[(a,b,i) for i in range(-2,8)
                    if 480*i+d<=sum(times[a:b])*480 and 480*(i+1)+d>=sum(lo[a:b])]
    out=[]
    for x,y in combinations(cat,2):
        for p,q in product(windows[x],windows[y]):
            m=[r[:] for r in base]
            for a,b,i in (p,q):
                m[a][b]=min(m[a][b],480*(i+1)+d)
                m[b][a]=min(m[b][a],-480*i-d)
            for k in range(n+1):
                for row in m:
                    for j in range(n+1):
                        row[j]=min(row[j],row[k]+m[k][j])
            if all(m[k][k]>=0 for k in range(n+1)):
                out.append((x,y,p[2],q[2],-m[n][0],m[0][n]))
    return out


def evaluate(branches,ts):
    costs={}
    for x,y,i,j,l,u in branches:
        m=sum((l>=t)!=(u>=t) for t in ts)
        for a,b,k in ((x,y,i),(y,x,j)):
            r=costs.setdefault(a,{}).setdefault(k,{})
            r[b]=max(r.get(b,0),m)
    fixed,adaptive=5,5
    for x,rows in costs.items():
        choices=set(costs)-{x}
        fixed=min(fixed,*(max(r[y] for r in rows.values()) for y in choices))
        adaptive=min(adaptive,min(max(r[y] for r,y in zip(rows.values(),policy))
                                  for policy in product(choices,repeat=len(rows))))
    return fixed,adaptive


def loss(branches,ts,r):
    # Include the left face of the closed cube and just above every cut.
    ends={v for *_,l,u in branches for v in (l,u)}
    options=[[t-r]+[e+0.25 for e in ends if t-r<=e<t+r] for t in ts]
    for targets in product(*options):
        f,a=evaluate(branches,targets)
        if f==a:
            return True
    return False


class TestPhase(unittest.TestCase):
    def test_map(self):
        certs={(v['gaps'],v['phase_tick']):v for v in json.loads(
            (HERE/'certificates.json').read_text())}
        with (HERE/'phase.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        self.assertEqual(len(rows),960)
        for row in rows:
            n,d=int(row['gaps']),int(row['phase_tick'])
            b=direct(n,d)
            ts=CASES[n][-1]
            self.assertEqual(len(b),int(row['leaves']))
            self.assertEqual(evaluate(b,ts),(int(row['fixed']),int(row['adaptive'])))
            if (n,d) in certs:
                self.assertEqual(sorted(b),sorted(map(tuple,certs[n,d]['branches'])))
            if int(row['gain']):
                r=int(row['radius_tick'])
                if r:
                    self.assertFalse(loss(b,ts,r-0.5))
                self.assertEqual(loss(b,ts,r),bool(int(row['loss_attained'])))
                self.assertTrue(loss(b,ts,r+0.5))
        for n in CASES:
            self.assertEqual(sorted(direct(n,0)),sorted((x,y,i+1,j+1,l,u)
                for x,y,i,j,l,u in direct(n,480)))


if __name__=='__main__':
    unittest.main()
