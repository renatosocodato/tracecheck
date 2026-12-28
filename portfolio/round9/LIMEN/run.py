"""Exact paired cost accounting for ordered calibration questions."""
import argparse
import csv
import time
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
NAMES=('29','26D','26CD')


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def classify(rows):
    # Every feasible comparison with a nonconstant first bit incurs a.
    # A bit is avoidable only when one side has no feasible transcript.
    for r in rows:
        i,k=int(r['i']),int(r['first_cut'])
        ask=18<k<70
        y=r['zero'] if k<=18 else r['one']
        if i==-1:
            assert int(r['count'])==0
            kind='skip'
        elif i in (0,1):
            assert ask and (r['zero'],r['one'])==('CD','D')
            assert (int(r['bit']),int(r['j']))==[(0,0),(1,2)][i]
            assert (28<=k<=36 if i==0 else 42<=k<=60)
            kind='mandatory'
        elif ask:
            kind='29'
        else:
            assert int(r['count'])==1 and int(r['j'])=={'D':1,'CD':3}[y]
            kind='26'+y
        r['representative']=kind
    assert len(rows)==676
    return rows


def states(extra=False):
    # Hundredths of seconds. No quantizer boundary ties on this support.
    grid=product((30,48,80),(25,75),range(25,200,50),range(75,300,50))
    if extra:
        grid=[(30,85,160,140),(30,85,160,240)]
    for delta,b,c,d in grid:
        assert all((v-delta)%100 for v in (b+c,d,c+d))
        i,j,h=((v-delta)//100 for v in (b+c,d,c+d))
        first=int(i in (0,1))
        final=int((i==0 and delta>=40 and h==0) or (i==1 and delta<60 and j==2))
        yield dict(delta=delta,B=b,C=c,D=d,i=i,jD=j,jCD=h,early=first,late=final,
                   p=int(i==2),u=int(i==2 and j==1),v=int(i==2 and h==3))


def counts(s,name):
    return s['early']+s['p']*(name=='29'),s['late']+s['u']*(name=='26D')+s['v']*(name=='26CD')


def main(root):
    start=time.process_time()
    with (root/'portfolio/round8/LIMEN/branches.csv').open() as f:
        write('options.csv',classify(list(csv.DictReader(f))))
    data=list(states())
    assert len(data)==120
    extra=list(states(True))
    write('witnesses.csv',extra)
    assert {(s['u'],s['v']) for s in data+extra if s['p']}==set(product((0,1),repeat=2))
    assert any(s['late'] and s['early'] for s in data)
    summary=[]
    prices=[]
    for label,ratio in [('uniform',Q(1)),('D_up',Q(4)),('D_down',Q(1,4))]:
        weights=[ratio if s['u'] else Q(1) for s in data]
        norm=sum(w*s['p'] for s,w in zip(data,weights))/sum(s['p'] for s in data)
        for s,w in zip(data,weights):
            s[label]=(w/norm if s['p'] else Q(1))/len(data)
        assert sum(s[label] for s in data)==1
        e,l,p,u,v=[sum(s[label]*s[k] for s in data) for k in ('early','late','p','u','v')]
        summary.append(dict(scenario=label,early=e,late=l,p=p,u=u,v=v,
                            qD=u/p,qCD=v/p,crossover=min(u,v)/p))
        for a in sorted({Q(0),Q(1,4),Q(1,2),Q(1),Q(2),u/p,v/p}):
            costs={name:[a*x+y for x,y in (counts(s,name) for s in data+extra)] for name in NAMES}
            means={name:sum(s[label]*c for s,c in zip(data,costs[name])) for name in NAMES}
            assert list(means.values())==[a*e+l+z for z in (a*p,u,v)]
            best=[min(z) for z in zip(*costs.values())]
            for name in NAMES:
                worst=max(costs[name])
                regret=max(c-b for c,b in zip(costs[name],best))
                assert worst==a+1 and regret==(a if name=='29' else 1)
                prices.append(dict(scenario=label,a_over_b=a,policy=name,mean=means[name],
                                   optimal=int(means[name]==min(means.values())),worst=worst,
                                   max_regret=regret))
    write('states.csv',data)
    write('frontier.csv',summary)
    write('prices.csv',prices)
    print('CPU seconds',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
