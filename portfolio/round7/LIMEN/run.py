"""One ordered bit between measurements. Integer stratum ids on [0,1)."""
import argparse
import csv
import importlib.util
import json
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ZONES={'E':range(18,28),'M':range(36,42),'R':range(60,70)}


def load(repo,n):
    spec=importlib.util.spec_from_file_location('r'+str(n),repo/f'round{n}/LIMEN/run.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def domain(n,label):
    if label=='all':
        return list(range(80))
    if n==3:
        assert label=='gain'
        return list(range(40,60))
    if label=='0.25+0.80':
        return [20,64]
    return [s for z in label for s in ZONES[z]]


def solve(prev,parts,idx,cat,final):
    # For 1[delta<c], odd c represents all cuts inside the same open stratum.
    # Both bit values then contain the truth patterns of that stratum.
    curves={x:{} for x in cat}
    cache={}
    def side(group):
        if group not in cache:
            union={}
            for s in group:
                for k,v in parts[s].items():
                    union[k]=max(union.get(k,0),prev.cost(v)) if final else union.get(k,0)|v
            costs=union if final else {k:prev.cost(v) for k,v in union.items()}
            cache[group]=prev.analyze(costs)['choices'] if costs else {}
        return cache[group]

    for cut in range(81):
        one=side(tuple(s for s in idx if s<cut or s==cut and cut%2))
        zero=side(tuple(s for s in idx if s>=cut))
        for x in cat:
            for i in sorted(set(one.get(x,{}))|set(zero.get(x,{}))):
                best=[]
                for side_cost in (zero,one):
                    options=side_cost.get(x,{}).get(i,{})
                    best.append(min((m,y) for y,m in options.items()) if options else (0,'-'))
                curves[x].setdefault(i,[]).append((max(t[0] for t in best),best[0][1],best[1][1]))
    roots={}
    for x,rows in curves.items():
        global_cost=[max(row[k][0] for row in rows.values()) for k in range(81)]
        conditional=max(min(v[0] for v in row) for row in rows.values())
        policy={}
        for i,row in rows.items():
            safe=[k for k,v in enumerate(row) if v[0]<=conditional]
            assert safe==list(range(min(safe),max(safe)+1))
            k=(min(safe)+max(safe))//2
            policy[i]=dict(first_cut=min(safe),last_cut=max(safe),cut=k,
                           zero=row[k][1],one=row[k][2])
        roots[x]=dict(global_min=min(global_cost),conditional=conditional,
                      global_cost=global_cost,policy=policy)
    return roots


def main(root):
    start=time.process_time()
    repo=root/'portfolio'
    base,prev=load(repo,4),load(repo,5)
    cases=json.loads((repo/'round3/LIMEN/certificates.json').read_text())
    with (repo/'round6/LIMEN/regions.csv').open() as stream:
        prior=list(csv.DictReader(stream))
    summary,profiles,policies=[],[],[]
    for case in cases:
        n=len(case['times'])
        models=base.build(case)
        ts=[round(t*base.S) for t in case['thresholds']]
        parts=[prev.point(base,models,ts,6*s) for s in range(80)]
        for old in prior:
            if int(old['gaps'])!=n:
                continue
            label=old['region']
            for final in (False,True):
                roots=solve(prev,parts,domain(n,label),case['catalog'],final)
                common=dict(gaps=n,region=label,exact_final=int(final))
                baseline=int(old['late_A' if final else 'hidden_A'])
                full=int(old['between_A'])
                g=min(v['global_min'] for v in roots.values())
                a=min(v['conditional'] for v in roots.values())
                assert full<=a<=g<=baseline
                assert baseline==min(v['global_cost'][0] for v in roots.values())
                summary.append(dict(**common,no_bit=baseline,global_cut=g,index_cut=a,
                                    full_between=full,best_first=' '.join(x for x,v in roots.items()
                                                                        if v['conditional']==a)))
                policies.append(dict(**common,roots=roots))
                for x,v in roots.items():
                    for c,m in enumerate(v['global_cost']):
                        profiles.append(dict(**common,first=x,cut_id=c,global_cost=m,
                                             index_cost=v['conditional']))
    write('results.csv',summary)
    write('cuts.csv',profiles)
    (HERE/'policies.json').write_text(json.dumps(policies,indent=2)+'\n')
    print('CPU seconds',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
