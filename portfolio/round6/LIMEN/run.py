"""LIMEN: minimax timing of a common calibration disclosure."""
import argparse
import csv
import importlib.util
import json
import time
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent
ZONES={'E':range(18,28),'M':range(36,42),'R':range(60,70)}


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path/name/'run.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def between(states):
    roots={x:max(v['roots'][x] for v in states) for x in states[0]['roots']}
    # A separate control can react to calibration but ignores the first reading.
    blind={x:max(min(m for pair,m in v['pairs'].items() if x in pair.split('+'))
                 for v in states) for x in roots}
    best=min(roots.values())
    return dict(between_A=best,between_no_index=min(blind.values()),
                optimal_first=" ".join(x for x in roots if roots[x]==best))


def main(root):
    start=time.process_time()
    repo=root/'portfolio'
    base=load(repo/'round4','LIMEN')
    prev=load(repo/'round5','LIMEN')
    prev.HERE=HERE
    directory=repo/'round5/LIMEN'
    cases=json.loads((repo/'round3/LIMEN/certificates.json').read_text())
    points={}
    groups=[]
    certs={}
    for case in cases:
        n=len(case['times'])
        ts=[round(t*base.S) for t in case['thresholds']]
        models=base.build(case)
        states=[]
        parts=[]
        for i in range(80):
            table=prev.point(base,models,ts,6*i)
            state=prev.analyze({k:prev.cost(v) for k,v in table.items()})
            states.append(state)
            parts.append((table,state['fixed'],state['adaptive']))
        points[n]=states
        sets={'all':range(80)}
        if n==3:
            sets['gain']=range(40,60)
        else:
            for size in (1,2,3):
                for names in combinations(ZONES,size):
                    sets[''.join(names)]=[i for z in names for i in ZONES[z]]
            sets['0.25+0.80']=[20,64]
        for label,idx in sets.items():
            row,hidden=prev.evaluate([parts[i] for i in idx])
            row.pop('roots')
            mid=between([states[i] for i in idx])
            # If no first-index dependence is allowed, the windows still
            # depend on calibration. A precommitted pair cannot do that.
            assert row['known_A']<=mid['between_A']<=row['late_A']<=row['hidden_A']
            assert row['known_F']<=mid['between_no_index']<=row['late_F']
            if n==4 and label=='EMR':
                # Representatives 0.25, 0.50 and 0.80 s. Index zero is feasible
                # at each one for either viable first window.
                for i,j in combinations((20,40,64),2):
                    _,joint=prev.evaluate([parts[i],parts[j]])
                    certs[f'{i}+{j}']=joint['choices']
                    for x in ('D','BC'):
                        assert min(joint['choices'][x][0].values())==3
            groups.append(dict(gaps=n,region=label,**row,**mid))
            if n==4 and label in ZONES:
                certs[label]=dict(roots=hidden['roots'],choices=hidden['choices'],
                                  policy=hidden['policy'],pairs=hidden['pairs'])
        certs[str(n)]=[dict(index=i,roots=s['roots'],policy=s['policy'],pairs=s['pairs'])
                       for i,s in enumerate(states)]
    prev.write('regions.csv',groups)
    rows=[]
    for kind in ('intervals','two_strata'):
        with (directory/(kind+'.csv')).open() as stream:
            for r in csv.DictReader(stream):
                n,i,j=map(int,(r['gaps'],r['first'],r['last']))
                states=points[n]
                selected=states[i:j+1] if kind=='intervals' else [states[i],states[j]]
                mid=between(selected)
                assert int(r['known_A'])==mid['between_A']<=int(r['late_A'])
                assert int(r['known_F'])==mid['between_no_index']<=int(r['late_F'])
                r.pop('roots')
                rows.append(dict(kind=kind,**r,**mid))
    assert len(rows)==12800
    prev.write('replay.csv',rows)
    (HERE/'policies.json').write_text(json.dumps(certs,indent=2)+'\n')
    print('CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
