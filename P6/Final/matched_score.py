"""Reconstruct scores, including the menu remapping, from all raw logits."""
from pathlib import Path
from collections import Counter
import json,numpy as np
from paired import dataset,prompt,label
from matched_run import plan,normalize
from tracecheck.exact import Trace
from tracecheck.reference import partition
from fractions import Fraction as Q
def estimate(v):
    x=np.asarray(v,dtype=float)*100
    idx=np.random.default_rng(16122026).integers(0,len(x),(10000,len(x)))
    return dict(percent=float(x.mean()),interval=np.percentile(x[idx].mean(axis=1),[2.5,97.5]).tolist())

def score():
    params,jobs=plan()
    groups,checks=dataset()
    log=list(map(json.loads,Path('results/matched.jsonl').read_text().splitlines()))
    assert len(log)==len(jobs)
    by={}
    for rec,job in zip(log,jobs):
        assert (rec['uid'],rec['arm'],rec['request'])==job[:3]
        assert len(rec['logits'])==8 and rec['seconds']>0 and 0<rec['tokens']<=750
        normalize(rec['logits'])
        by[job[:2]]=rec['logits']
    cases=[];errors=[];repeats=0
    for g in groups:
        for r in g:
            t=Trace.read(r['trace'])
            if r['mode'] in ('hold','span','linear'):
                total=sum((b-a for _,a,b in partition(t.time,t.signal,t.low,t.high,r['mode'])),Q())
                assert r['gold']==r['mode']+(' supported' if total==Q(r['value']) else ' contradicted')
            uid=r['uid']
            for arm in (['A','B','repeat'] if r['again'] else ['A','B']):
                _,menu=prompt(r,arm)
                v=by[uid,arm];i=v.index(max(v))
                r[arm]=label(menu[i]);r[arm+'letter']='ABCDEFGH'[i]
                r[arm+'ok']=int(r[arm]==r['gold'])
                r[arm+'mode']=int(menu[i].mode==r['mode'])
            if r['again']:
                errors.append(max(abs(a-b) for a,b in zip(by[uid,'A'],by[uid,'repeat'])))
                repeats+=int(r['A']==r['repeat'])
            cases.append(r)
    repeat=dict(same=repeats,n=len(errors),max_error=max(errors))
    assert len(errors)==repeats==64 and max(errors)<=1e-4,repeat
    arms={}
    for arm in 'AB':
        pairs={}
        for flip in [True,False]:
            sub=[g for g in groups if g[0]['flip']==flip]
            values=[]
            for g in sub:
                pair=[r for r in g if r['mode'] in r['pair']]
                assert len(pair)==2 and len(set(r['mode'] for r in pair))==2
                values.append(int(all(r[arm+'ok'] for r in pair)))
            assert len(values)==32
            pairs['change' if flip else 'retain']=dict(both=sum(values),out_of=32,
                **estimate(np.array(values).reshape(16,2).mean(axis=1)))
        correct=[r[arm+'ok'] for r in cases]
        arms[arm]=dict(joint=sum(correct),accuracy=estimate(np.reshape(correct,(32,10)).mean(axis=1)),
            mode=sum(r[arm+'mode'] for r in cases),pairs=pairs,
            all_five=sum(all(r[arm+'ok'] for r in g) for g in groups),
            unsafe=sum(r['gold'].endswith('defer') and not r[arm].endswith('defer') for r in cases),
            by_truth={k:sum(r[arm+'ok'] for r in cases if r['gold'].endswith(k)) for k in ('supported','contradicted','defer')},
            language={k:sum(r[arm+'ok'] for r in cases if r['language']==k) for k in ('en','pt')},
            letters=dict(Counter(r[arm+'letter'] for r in cases)))
    delta=np.array([r['Bok']-r['Aok'] for r in cases]).reshape(32,10).mean(axis=1)
    null=np.random.default_rng(16122026).choice([-1,1],(10000,32))
    diff=estimate(delta)
    diff['swap_reference']=np.percentile((null*delta).mean(axis=1)*100,[2.5,97.5]).tolist()
    changed=[int(r['A']!=r['B']) for r in cases]
    return dict(controls=checks,arms=arms,repeat=repeat,delta=diff,
                changed=sum(changed),discordance=estimate(np.reshape(changed,(32,10)).mean(axis=1)),
                changed_rule=sum(r['A'].split()[0]!=r['B'].split()[0] for r in cases),
                same_letter=sum(r['Aletter']==r['Bletter'] for r in cases),
                tokens=sum(r['tokens'] for r in log),seconds=sum(r['seconds'] for r in log)),groups
if __name__=='__main__':
    report,_=score()
    Path('results/matched.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
