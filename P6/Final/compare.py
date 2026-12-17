"""Offline cross-checkpoint analysis of matched prompts."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from compare_run import sealed,logs,large_log,read,sha,normalize
from matched_score import score,estimate
from paired import MODES,OPTIONS,prompt,label
from tracecheck.exact import verify
from retrieval.embed import ridge
from studies.lexicon import lexicon

def e5():
    lab=Path('../Lab')
    cal,test=[read(lab/f'studies/{k}.json') for k in ('cal','test')]
    keys,ref=[read(lab/f'studies/{k}_key.json') for k in ('cal','test')]
    families=lambda d:{v['family'] for v in d.values()}
    assert len(cal)==len(keys)==80 and len(test)==len(ref)==320
    assert len(families(keys))==8 and len(families(ref))==32
    assert not (families(keys)&families(ref)) and not (set(keys)&set(ref))
    routes=read(lab/'retrieval/routes.json')
    file=lab/'retrieval/vectors.npy'
    assert sha(file)==routes['sha']
    vec=np.load(file,allow_pickle=False)
    assert vec.shape==(400,384)
    scores=ridge(vec[:80],np.array([MODES.index(keys[c['id']]['mode']) for c in cal]),vec[80:])
    pred={c['id']:MODES[int(i)] for c,i in zip(test,scores.argmax(axis=1))}
    assert pred=={k:v['label'] for k,v in routes['cases'].items()}
    assert sum(pred[k]==ref[k]['mode'] for k in pred)==217
    return pred

def verdict(r,m):
    v=verify(dict(trace=r['trace'],method=m,claim=dict(unit='s',value=r['value'])))
    return m+' '+(v['verdict'] if m in MODES[:3] else 'defer')

def mean_family(xs):
    return np.array(xs,dtype=float).reshape(32,10).mean(axis=1)

def pair_values(groups,arm,flip):
    pairs=[[r for r in g if r['mode'] in r['pair']] for g in groups if g[0]['flip']==flip]
    assert len(pairs)==32 and all(len(p)==2 for p in pairs)
    return np.array([int(all(r[arm]==r['gold'] for r in p)) for p in pairs]).reshape(16,2).mean(axis=1)

def summary(groups,arm):
    rows=sum(groups,[])
    joint=[int(r[arm]==r['gold']) for r in rows]
    pairs={}
    for flag,k in [(True,'change'),(False,'retain')]:
        v=pair_values(groups,arm,flag)
        pairs[k]=dict(both=int(v.sum()*2),out_of=32,**estimate(v))
    return dict(joint=sum(joint),accuracy=estimate(mean_family(joint)),pairs=pairs,
        mode=sum(r[arm].split()[0]==r['mode'] for r in rows),
        all_five=sum(all(r[arm]==r['gold'] for r in g) for g in groups),
        unsafe=sum(r['gold'].endswith('defer') and not r[arm].endswith('defer') for r in rows),
        language={lang:sum(r[arm]==r['gold'] for r in rows if r['language']==lang) for lang in ['en','pt']},
        by_truth={k:sum(r[arm]==r['gold'] for r in rows if r['gold'].endswith(k)) for k in ('supported','contradicted','defer')})

def shuffled(groups,arm):
    index=[label(v) for v in OPTIONS]
    ordered=[sorted(g,key=lambda r:MODES.index(r['mode'])) for g in groups]
    seq=lambda field:np.array([[index.index(r[field]) for r in g] for g in ordered]).reshape(32,2,5)
    truth,resp=seq('gold'),seq(arm)
    shifts=np.random.default_rng(16122026).random((10000,32,5)).argsort(axis=2)
    counts=(np.take_along_axis(resp[None],shifts[:,:,None,:],axis=3)==truth).sum(axis=(1,2,3))
    return dict(mean=float(counts.mean()),range95=np.percentile(counts,[2.5,97.5]).tolist())

def stability(rows,a,b):
    changes=[int(r[a]!=r[b]) for r in rows]
    return dict(changed=sum(changes),discordance=estimate(mean_family(changes)),
        rule_changes=sum(r[a].split()[0]!=r[b].split()[0] for r in rows),
        same_letter=sum(r[a+'letter']==r[b+'letter'] for r in rows),
        stable_correct=sum(r[a]==r[b]==r['gold'] for r in rows),
        fixes=sum(r[a]!=r['gold']==r[b] for r in rows),
        breaks=sum(r[a]==r['gold']!=r[b] for r in rows),
        wrong_to_different_wrong=sum(r[a]!=r[b] and r['gold'] not in (r[a],r[b]) for r in rows),
        delta=estimate(mean_family([int(r[b]==r['gold'])-int(r[a]==r['gold']) for r in rows])))

def compare():
    _,params,jobs,old=sealed()
    raw=logs(large_log)
    assert len(raw)==704 and read('results/token_check.json')['matched']==704
    by={}
    for j,r,small in zip(jobs,raw,old):
        assert j[:3]==(r['uid'],r['arm'],r['request'])
        assert r['seconds']>0 and r['tokens']==small['tokens'] and len(r['logits'])==8
        normalize(r['logits'])
        by[j[:2]]=r['logits']
    baseline,groups=score()
    assert baseline==read('results/matched.json')
    rows=sum(groups,[])
    pred=e5()
    repeat=[];same=0
    for r in rows:
        uid=r['uid']
        assert verdict(r,r['mode'])==r['gold']
        r['ridge']=verdict(r,pred[uid])
        r['lex']=verdict(r,lexicon(r['text']))
        for arm in (['A','B','repeat'] if r['again'] else ['A','B']):
            _,menu=prompt(r,arm)
            v=by[uid,arm];i=v.index(max(v))
            r['L'+arm]=label(menu[i]);r['L'+arm+'letter']='ABCDEFGH'[i]
            if arm!='repeat':
                for a in [arm,'L'+arm]:r[a+'exact']=verdict(r,r[a].split()[0])
        if r['again']:
            repeat.append(max(abs(x-y) for x,y in zip(by[uid,'A'],by[uid,'repeat'])))
            same+=int(r['LA']==r['Lrepeat'])
    assert len(repeat)==64
    report=dict(repeat=dict(n=64,same=same,max_error=max(repeat),passed=same==64 and max(repeat)<=1e-4),
        gold_defined=192,arms={},deltas={},shuffles={},letters={},cost={})
    for arm in ['A','B','LA','LB','ridge','lex','Aexact','Bexact','LAexact','LBexact']:
        report['arms'][arm]=summary(groups,arm)
    for a in ['A','B','LA','LB']:
        assert report['arms'][a]['mode']==report['arms'][a+'exact']['joint']
        report['letters'][a]=dict(Counter(r[a+'letter'] for r in rows))
        report['shuffles'][a]=shuffled(groups,a)
    for a in 'AB':
        assert all(baseline['arms'][a][k]==v for k,v in report['arms'][a].items())
        report['deltas'][a]=dict(joint=estimate(mean_family([int(r['L'+a]==r['gold'])-r[a+'ok'] for r in rows])),
            **{name:estimate(pair_values(groups,'L'+a,flag)-pair_values(groups,a,flag)) for name,flag in [('change',True),('retain',False)]})
    for k,data in [('small',old),('large',raw)]:
        report['cost'][k]=dict(tokens=sum(r['tokens'] for r in data),seconds=sum(r['seconds'] for r in data))
    report.update(small=stability(rows,'A','B'),large=stability(rows,'LA','LB'))
    for k,fun in [('stable',lambda r,a,b:r[a]==r[b]==r['gold']),('discordance',lambda r,a,b:r[a]!=r[b])]:
        report['deltas'][k]=estimate(mean_family([int(fun(r,'LA','LB'))-int(fun(r,'A','B')) for r in rows]))
    return report,groups
if __name__=='__main__':
    report,_=compare()
    Path('results/comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['repeat'])
