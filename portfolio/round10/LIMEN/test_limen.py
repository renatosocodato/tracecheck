"""Independent prefix distances, direct subset search and exact rounding."""
import csv
import time
from fractions import Fraction as Q
from itertools import combinations,product
from pathlib import Path
from math import floor
from unittest import TestCase,main

HERE=Path(__file__).resolve().parent


def geometry(n,d,k,mode):
    q=k*d
    H=Q(n-1)+Q(1,d)
    h=2*Q(1,d*(8*n+17))
    if mode=='aligned':
        h=Q(1,q)
        knots=[0,H-(2*n+3)*h]+[H-j*h for j in range(n,-1,-1)]
        phi=(n+2)*h
        start=h
    else:
        knots=[0,H-(2*n+4)*h]+[H-j*h for j in range(n,-1,-1)]
        phi=(n+Q(5,2))*h
        start=h/2
    edges=[0]+[phi-start+i for i in range(n)]+[knots[1]-start]
    targets=[start+(n+1)*h+v+(i+1)*h for i,v in enumerate(edges)]
    def snap(t):
        return Q(floor(t*q+Q(1,2)),q)
    if mode!='aligned':
        knots=list(map(snap,knots))
    if mode=='all':
        phi=snap(phi)
        targets=list(map(snap,targets))
    scale=q*(8*n+17)
    assert all((v*scale).denominator==1 for v in [h,start,phi,*knots,*targets])
    gaps=[int((b-a)*scale) for a,b in zip(knots,knots[1:])]
    low=[min(g,int(scale*(h if i else start))) for i,g in enumerate(gaps)]
    return scale,gaps,low,int(phi*scale),[int(t*scale) for t in targets]


def shortest(geom):
    unit,hi,lo,phi,ts=geom
    N=len(hi)
    size=N+1
    base=[[0 if i==j else 1000*unit for j in range(size)] for i in range(size)]
    for i in range(N):
        base[i][i+1]=hi[i]
        base[i+1][i]=-lo[i]
    windows=[]
    for x in range(N):
        a,b=(0,1) if not x else (1,x+1)
        windows.append([(a,b,j) for j in range(-1,N+1)
                        if j*unit+phi<=sum(hi[a:b]) and (j+1)*unit+phi>=sum(lo[a:b])])
    risks=[{} for _ in windows]
    for x,y in combinations(range(N),2):
        for p,q in product(windows[x],windows[y]):
            m=[r[:] for r in base]
            for a,b,j in (p,q):
                m[a][b]=min(m[a][b],(j+1)*unit+phi)
                m[b][a]=min(m[b][a],-j*unit-phi)
            for k in range(size):
                for row in m:
                    if row[k]>=100*unit:
                        continue
                    for t,z in enumerate(m[k]):
                        if row[k]+z<row[t]:
                            row[t]=row[k]+z
            if any(m[i][i]<0 for i in range(size)):
                continue
            cost=sum(-m[N][0]<t<=m[0][N] for t in ts)
            for a,i,b in ((x,p[2],y),(y,q[2],x)):
                r=risks[a].setdefault(i,{})
                r[b]=max(cost,r.get(b,0))
    def root(x,catalog):
        return max(min(r[y] for y in catalog if y!=x) for r in risks[x].values())
    full=tuple(root(x,range(N)) for x in range(N))
    for k in range(2,N+1):
        for cat in combinations(range(N),k):
            if min(root(x,cat) for x in cat)==min(full):
                return full,k


class Replay(TestCase):
    def test_domain(self):
        with (HERE/'cases.csv').open() as f:
            data=list(csv.DictReader(f))
        self.assertEqual(len(data),4230)
        checked={}
        for r in data:
            n,d,k=map(int,(r['n'],r['d'],r['k']))
            mode=r['variant']
            if mode=='aligned':
                self.assertEqual(r['survives']=='1',k>=3*n+6)
            if r['tie']=='up':
                self.assertEqual({**r,'tie':'down'},checked[n,d,k,mode])
                continue
            checked[n,d,k,mode]=r
            g=geometry(n,d,k,mode)
            _,hi,_,_,ts=g
            valid=min(hi)>0 and len(set(ts))==len(ts) and min(ts)>=0 and max(ts)<=sum(hi)
            self.assertEqual(valid,r['status']=='ok')
            if valid:
                roots,size=shortest(g)
                self.assertEqual(roots,tuple(map(int,r['roots'].split())))
                self.assertEqual((min(roots),size),(int(r['optimum']),int(r['minimum'])))


    def test_phase(self):
        with (HERE/'phase.csv').open() as f:
            data=list(csv.DictReader(f))
        self.assertEqual(len(data),180)
        for row in data:
            n,d,k,s=map(int,(row['n'],row['d'],row['k'],row['shift_eighths']))
            u,hi,lo,o,t=geometry(n,d,k,'aligned')
            vals=8*u,[8*v for v in hi],[8*v for v in lo],8*o+s*(8*n+17),[8*v for v in t]
            roots,size=shortest(vals)
            self.assertEqual(roots,tuple(map(int,row['roots'].split())))
            self.assertEqual(size,int(row['minimum']))
            self.assertEqual((min(roots),size),(1,n+2) if 0<=s<4 else (2,2))


if __name__=='__main__':
    start=time.process_time()
    result=main(exit=False).result
    print('CPU',time.process_time()-start)
    raise SystemExit(not result.wasSuccessful())
