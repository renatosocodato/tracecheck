"""Shared calibration error. Physical coordinates in eighths of a time tick."""
import argparse
import csv
import time
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent


def design(n,d,mode):
    # r_i and cuts are in normalized coordinates. Thresholds below are physical.
    old=mode=='original'
    flat=mode=='constant'
    step=1 if old else 2
    p=1 if old else 2 if flat else 0
    c0=1 if not flat else 2
    cn=c0+n*step
    k=cn+2*p+1+cn+1+n*step
    if mode=='short':
        k-=1
    Q=k*d
    H=(n-1)*Q+k
    phi=cn+p
    nodes=([p]*(n+3) if old or flat else [1,0,0]+[4*(j%2) for j in range(1,n+1)])
    times=[H-n*step-(cn+1+p),cn+1+p]+[step]*n
    thresholds=[1 if mode in ('variable','short') else 2*p+n*step+1]
    if mode in ('variable','short'):
        thresholds[0]+=n*step
    thresholds += [phi+p+n*step+(i-1)*Q+c0+(i-1)*step+1 for i in range(1,n+1)]
    if old:
        # r_i = i+1, c_i = i+1
        assert thresholds[1]==phi+p+n+2
    thresholds.append(H)
    assert sum(times)==H and thresholds==sorted(set(thresholds))
    assert all(abs(a-b)<=2*t for a,b,t in zip(nodes,nodes[1:],times))
    assert max(nodes)*2<=3*Q
    return dict(n=n,d=d,mode=mode,k=k,Q=Q,phi=phi,nodes=nodes,times=times,ts=thresholds)


def leaves(g,s):
    scale=8
    n=g['n']
    a,b=[4*(x+y) for x,y in zip(g['nodes'],g['nodes'][1:3])]
    W=g['times'][0]*scale-a
    Z=g['times'][1]*scale-b
    T=sum(g['times'][2:])*scale
    L=a+b+T
    q=scale*g['Q']
    def cells(offset,width):
        origin=g['phi']*scale+s-offset
        for i in range((-origin-1)//q,(width-origin)//q+1):
            yield i,max(0,origin+i*q),min(width,origin+(i+1)*q)
    readings=[list(cells(a,W))]+[list(cells(b+sum(g['times'][2:2+j])*scale,Z))
                                  for j in range(n+1)]
    result={}
    for x,y in combinations(range(n+2),2):
        for i,l,u in readings[x]:
            for j,v,w in readings[y]:
                if x==0:
                    lo,hi=l+v,u+w
                else:
                    if max(l,v)>min(u,w):
                        continue
                    lo,hi=max(l,v),W+min(u,w)
                result[x,y,i,j]=(lo+L,hi+L)
    return result


def risks(g,table):
    costs=[{} for _ in range(g['n']+2)]
    for (x,y,i,j),(l,u) in table.items():
        m=sum(l<8*t<=u for t in g['ts'])
        for a,b,r in ((x,y,i),(y,x,j)):
            row=costs[a].setdefault(r,{})
            row[b]=max(row.get(b,0),m)
    return costs


def evaluate(tables):
    N=len(tables[0])
    def scores(cat):
        return [[max(min(row[y] for y in cat if y!=x) for row in table[x].values())
                 for x in cat] for table in tables]
    ids=range(N)
    roots=scores(ids)
    optimum=max(map(min,roots))
    def value(cat):
        return max(map(min,scores(cat)))
    removed=[value([x for x in ids if x!=z]) for z in ids]
    if min(removed)>optimum:
        catalog=tuple(ids)
    else:
        catalog=next(cat for size in range(2,N) for cat in combinations(ids,size)
                     if value(cat)==optimum)
    return dict(cost=optimum,size=len(catalog),catalog=' '.join(map(str,catalog)),
                removed=' '.join(map(str,removed)),roots=' / '.join(' '.join(map(str,r)) for r in roots))


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(root):
    start=time.process_time()
    with (root/'portfolio/round10/LIMEN/phase.csv').open() as f:
        prior={(int(r['n']),int(r['d']),int(r['shift_eighths'])):r for r in csv.DictReader(f)}
    rows,instances=[],[]
    for n in range(1,7):
        for d in (1,2,100):
            for mode in ('original','short','variable','constant'):
                g=design(n,d,mode)
                info=dict(n=n,d=d,mode=mode,k=g['k'])
                instances.append({k:' '.join(map(str,v)) if isinstance(v,list) else v for k,v in g.items()})
                union={}
                tables=[]
                for s in range(-2,3):
                    leaves_s=leaves(g,s)
                    for key,(l,u) in leaves_s.items():
                        a,b=union.get(key,(l,u))
                        union[key]=min(a,l),max(b,u)
                    tables.append(risks(g,leaves_s))
                    point=evaluate(tables[-1:])
                    if mode=='original' and (n,d,s) in prior:
                        assert prior[n,d,s]['roots']==point['roots']
                    rows.append(dict(**info,regime=str(s),**point))
                rows.append(dict(**info,regime='known',**evaluate(tables)))
                rows.append(dict(**info,regime='hidden',**evaluate([risks(g,union)])))
    write('instances.csv',instances)
    write('results.csv',rows)
    print('CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
