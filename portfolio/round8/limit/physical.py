"""Rebuild physical signals using one sensor origin and prefix-difference bounds."""
import importlib.util
import json
from itertools import combinations, product
from string import ascii_uppercase
from run import HERE, design

spec=importlib.util.spec_from_file_location('sensor',HERE.parents[1]/'round4/LIMEN/run.py')
sensor=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensor)


def physical_leaves(ticks,U,names):
    # All nodes are 4. A gap shorter than one second cannot leave [3,6].
    lower=[min(v,U) for v in ticks]
    windows={}
    for w in names:
        a=ascii_uppercase.index(w[0])
        b=a+len(w)
        windows[w]=[(a,b,i) for i in range((sum(lower[a:b])-1)//U,sum(ticks[a:b])//U+1)]
    for x,y in combinations(names,2):
        # Eliminate prefixes not used by either observation.
        end=len(ticks)
        points=sorted({0,end,*windows[x][0][:2],*windows[y][0][:2]})
        n=len(points)
        base=[[0 if a==b else 10**9 for b in points] for a in points]
        for k,(a,b) in enumerate(zip(points,points[1:])):
            base[k][k+1]=sum(ticks[a:b])
            base[k+1][k]=-sum(lower[a:b])
        for p,q in product(windows[x],windows[y]):
            dist=[r[:] for r in base]
            for a,b,i in (p,q):
                j,k=points.index(a),points.index(b)
                dist[j][k]=min(dist[j][k],(i+1)*U)
                dist[k][j]=min(dist[k][j],-i*U)
            for k in range(n):
                for row in dist:
                    for j in range(n):
                        row[j]=min(row[j],row[k]+dist[k][j])
            if all(dist[j][j]>=0 for j in range(n)):
                yield x,y,p[2],q[2],-dist[-1][0],dist[0][-1]


def check(m):
    U,A,B,C,ts,phases,private=design(m)
    sensor.S=U
    # Append fully in-band intervals so each prefix of the tail has the desired length.
    ends=[U-v for v in reversed(phases)]
    ticks=[A+U,C+U,B+U]+[v-u for u,v in zip([0]+ends,ends)]
    names=['AB']+[ascii_uppercase[1:3+i] for i in range(m,0,-1)]
    nodes=[4]*(len(ticks)+1)
    thresholds=[v+3*U+ends[-1] for v in ts]
    leaves=list(physical_leaves(ticks,U,names))
    fixed,adaptive,roots=sensor.score(leaves,thresholds)
    assert (fixed,adaptive,roots)==(2,1,'AB')
    removals={}
    for x in names:
        reduced=[r for r in leaves if x not in r[:2]]
        removals[x]=sensor.score(reduced,thresholds)[1]
        assert removals[x]>=2
    for p,target in zip(private,names[1:]):
        costs={y:max(sum(lo<t<=hi for t in thresholds)
                     for a,b,i,j,lo,hi in leaves if a=='AB' and b==y and i==p+2)
               for y in names[1:]}
        assert [y for y,v in costs.items() if v<=1]==[target]
    return dict(m=m,ticks_per_second=U,interval_ticks=ticks,nodes=nodes,origin=0,
                thresholds=thresholds,catalog=names,leaves=len(leaves),fixed=fixed,adaptive=adaptive,
                first=roots,cost_after_removal=removals)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    results=[check(m) for m in range(2,7)]
    (HERE/'physical.json').write_text(json.dumps(results,indent=2)+'\n')
