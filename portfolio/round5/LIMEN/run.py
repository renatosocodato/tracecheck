"""Exact shared-origin minimax using unions of feasible truth values."""
import argparse
import csv
import importlib.util
import json
import time
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent
S=480


def analyze(costs):
    pairs={}
    choices={}
    for (x,y,i,j),m in costs.items():
        name=x+'+'+y
        pairs[name]=max(pairs.get(name,0),m)
        for w,r,z in ((x,i,y),(y,j,x)):
            row=choices.setdefault(w,{}).setdefault(r,{})
            row[z]=max(row.get(z,0),m)
    policy={x:{i:min(row,key=lambda y:(row[y],y)) for i,row in rows.items()}
            for x,rows in choices.items()}
    roots={x:max(min(row.values()) for row in rows.values()) for x,rows in choices.items()}
    f,a=min(pairs.values()),min(roots.values())
    return dict(fixed=f,adaptive=a,pairs=pairs,roots=roots,policy=policy,choices=choices)


def point(base,models,ts,d):
    values={}
    for x,y,i,j,l,u in base.leaves(models,d):
        # Bits 0..4: possible rejection. Bits 5..9: possible acceptance.
        values[x,y,i,j]=sum((int(l<t)+32*int(u>=t))<<k for k,t in enumerate(ts))
    return values


def cost(bits):
    return (bits & (bits>>5)).bit_count()


def evaluate(parts):
    union={}
    delayed={}
    kf=ka=0
    for table,fx,ad in parts:
        kf,ka=max(kf,fx),max(ka,ad)
        for key,bits in table.items():
            union[key]=union.get(key,0)|bits
            delayed[key]=max(delayed.get(key,0),cost(bits))
    hidden=analyze({k:cost(v) for k,v in union.items()})
    late=analyze(delayed)
    row=dict(known_F=kf,known_A=ka,late_F=late['fixed'],late_A=late['adaptive'],
             hidden_F=hidden['fixed'],hidden_A=hidden['adaptive'],
             roots=' '.join(x for x,v in hidden['roots'].items() if v==hidden['adaptive']))
    for p in 'FA':
        assert row['known_'+p]<=row['late_'+p]<=row['hidden_'+p]
    hidden['leaves']=[[*k,''.join('?' if v>>j&1 and v>>(j+5)&1 else 'N' if v>>j&1 else 'Y'
                                  for j in range(5)),delayed[k]] for k,v in sorted(union.items())]
    return row,hidden


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main(root):
    start=time.process_time()
    repo=root/'portfolio'
    spec=importlib.util.spec_from_file_location('r4',repo/'round4/LIMEN/run.py')
    base=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    assert base.S==S
    cases=json.loads((repo/'round3/LIMEN/certificates.json').read_text())
    with (repo/'round4/LIMEN/phase.csv').open() as stream:
        prior={(int(r['gaps']),int(r['phase_tick'])):(int(r['fixed']),int(r['adaptive'])) for r in csv.DictReader(stream)}
    rows,certs,intervals,controls,examples=[],[],[],[],[]
    for case in cases:
        n=len(case['times'])
        models=base.build(case)
        ts=[round(t*S) for t in case['thresholds']]
        parts=[]
        for d in range(0,S,6):
            table=point(base,models,ts,d)
            result=analyze({k:cost(v) for k,v in table.items()})
            scores=result['fixed'],result['adaptive']
            assert all(prior[n,t]==scores for t in ([d] if d%12==0 else range(d-5,d+6)))
            parts.append((table,*scores))
        # Every connected subinterval is represented by its first and last stratum.
        for i in range(80):
            for j in range(i,80):
                row,_=evaluate(parts[i:j+1])
                intervals.append(dict(gaps=n,first=i,last=j,**row))
        zones={'all':(0,79)}
        zones.update({'gain':(40,59)} if n==3 else {'left':(18,27),'gain':(36,41),'right':(60,69)})
        for name,(i,j) in zones.items():
            row,policy=evaluate(parts[i:j+1])
            examples.append(dict(gaps=n,name=name,first=i,last=j,**row,hidden=policy))
        if n==4:
            for size in (2,3):
                for names in combinations(('left','gain','right'),size):
                    group=[parts[k] for name in names for k in range(zones[name][0],zones[name][1]+1)]
                    row,policy=evaluate(group)
                    examples.append(dict(gaps=n,name='+'.join(names),**row,hidden=policy))
        for i,j in combinations(range(80),2):
            row,_=evaluate([parts[i],parts[j]])
            controls.append(dict(gaps=n,first=i,last=j,**row))
        for center in ([240,320] if n==3 else [240]):
            limit=min(center,S-center)
            cuts=sorted({abs(center-d) for d in range(0,S+1,12) if abs(center-d)<=limit})
            previous=None
            for r in sorted(set(cuts)|{(a+b)//2 for a,b in zip(cuts,cuts[1:])}):
                def index(t):
                    return min(79,2*(t//12)+int(t%12!=0))
                i,j=index(center-r),index(center+r)
                row,policy=evaluate(parts[i:j+1])
                rows.append(dict(gaps=n,center_tick=center,radius_tick=r,
                                 kind='point' if r in cuts else 'open',first=i,last=j,**row))
                if row!=previous or r==limit:
                    print(n,center,r,row)
                    previous=row
                certs.append(dict(gaps=n,center_tick=center,radius_tick=r,**policy))
    assert len(intervals)==6480 and len(controls)==6320
    assert all(r['known_'+p]==r['hidden_'+p] for r in intervals for p in 'FA')
    write('two_strata.csv',controls)
    (HERE/'examples.json').write_text(json.dumps(examples,separators=(',',':'))+'\n')
    write('bands.csv',rows)
    write('intervals.csv',intervals)
    (HERE/'policies.json').write_text(json.dumps(certs,separators=(',',':'))+'\n')
    print('CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
