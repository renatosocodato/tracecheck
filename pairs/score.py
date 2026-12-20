"""Offline scorer, requiring no model files or network."""
from design import *
from run import check
from studies.lexicon import lexicon
from retrieval.embed import ridge
import math,numpy as np

def load_votes(name,ps):
    data=[json.loads(line) for line in (HERE/(name+'.jsonl')).read_text().splitlines()]
    votes={};raw={};ties=[];changed=[];delta=0
    for (key,text,menu),event in zip(jobs(ps),data,strict=True):
        assert key==event['key'] and 0<event['tokens']<=750 and event['seconds']>=0
        assert event['hash']==digest([name,text]) and len(event['ids'])==64
        scores=event['scores']
        assert len(scores)==8 and all(map(math.isfinite,scores)) and max(scores)>min(scores)
        raw[key]=scores
        votes[key]=menu[scores.index(max(scores))]
        if scores.count(max(scores))>1:ties.append(key)
    for k in raw:
        if k.endswith('/A2'):
            if votes[k]!=votes[k[:-1]]:changed.append(k)
            delta=max(delta,max(abs(a-b) for a,b in zip(raw[k],raw[k[:-1]])))
    return votes,dict(ties=ties,repeat_changes=changed,max_abs_logit_change=delta,
                      tokens=sum(r['tokens'] for r in data),seconds=round(sum(r['seconds'] for r in data),5))

def route(ps):
    cal=read(LAB/'studies/cal.json');key=read(LAB/'studies/cal_key.json')
    x=np.load(LAB/'retrieval/vectors.npy',allow_pickle=False)[:80]
    q=np.load(HERE/'vectors.npy',allow_pickle=False)
    assert x.shape==(80,384) and q.shape==(96,384) and np.isfinite(q).all()
    y=np.array([MODES.index(key[c['id']]['mode']) for c in cal])
    scores=ridge(x,y,q)
    return [MODES[j] for j in scores.argmax(axis=1)],int(((scores==scores.max(axis=1,keepdims=True)).sum(axis=1)>1).sum())

def verdict(m,yes):return m+(' supported' if yes else ' contradicted')
def corrected(r,m):
    return verdict(m,durations(r['trace'])[M.index(m)]==int(r['value'])) if m in M else m+' defer'

def controls(r):
    ds=durations(r['trace']);c=int(r['value'])
    nearest=[m for m,d in zip(M,ds) if d==c]
    # Ties retained in the counts, displayed choice uses canonical mode order.
    return {**{'oracle_exec_'+m:verdict(r['mode'],ds[j]==c) for j,m in enumerate(M)},
            'oracle_gap':verdict(r['mode'],structural(r,True)),
            'fixed_hold':corrected(r,'hold'),'nearest':verdict(nearest[0],True),
            'oracle_accept':verdict(r['mode'],True),'fixed_A':label(OPTIONS[r['menu'][0]]),
            'oracle_half':verdict(r['mode'],c*2<r['trace']['time'][-1]),
            'oracle_transition':verdict(r['mode'],structural(r))}

def score(rr,v):
    assert len(rr)==len(v)==192
    accurate=[r['gold']==a for r,a in zip(rr,v)]
    assert all(r['mode']==s['mode'] and r['text']==s['text'] and r['trace']==s['trace'] and r['menu']==s['menu'] and r['gold']!=s['gold'] for r,s in zip(rr[::2],rr[1::2]))
    hit=[int(a and b) for a,b in zip(accurate[::2],accurate[1::2])]
    acc=[int(a.endswith(' supported')) for a in v]
    truth=[r['gold'].endswith(' supported') for r in rr]
    pair=Counter();count=Counter()
    for b in range(0,192,6):
        for x,y in itertools.combinations([0,2,4],2):
            for u in (0,1):
                i,j=b+x+u,b+y+u
                k='change' if truth[i]!=truth[j] else ('yes_yes' if truth[i] else 'no_no')
                count[k]+=1;pair[k]+=int(accurate[i] and accurate[j])
    assert count==dict(change=128,yes_yes=32,no_no=32)
    def group(field):
        return {m:[sum(h for r,h in zip(rr[::2],hit) if r[field]==m),sum(r[field]==m for r in rr[::2])] for m in sorted(set(r[field] for r in rr))}
    return dict(triples=sum(all(hit[i:i+3]) for i in range(0,96,3)),pairs=sum(hit),joint=sum(accurate),modes=sum(a.split()[0]==r['mode'] for a,r in zip(v,rr)),
        accept_true=sum(a for a,t in zip(acc,truth) if t),accept_false=sum(a for a,t in zip(acc,truth) if not t),
        defers=sum(a.endswith(' defer') for a in v),by_rule=group('mode'),by_single=group('single'),by_language=group('lang'),
        rule_switch=dict(pair),family=[sum(hit[i:i+6]) for i in range(0,96,6)])

def summary():
    check();ps=panels();rr=list(items(ps));e5,ties=route(ps)
    info={'ridge_ties':ties};pred={}
    hashes=lambda name:[r["ids"] for r in map(json.loads,(HERE/(name+".jsonl")).read_text().splitlines())]
    assert hashes("small")==hashes("large")
    for name in ['small','large']:
        votes,info[name]=load_votes(name,ps)
        for arm in 'AB':
            v=[votes[r['uid']+'/'+arm] for r in rr]
            pred[name+arm]=v
            pred[name+arm+'_exact']=[corrected(r,a.split()[0]) for r,a in zip(rr,v)]
        a,b=pred[name+'A'],pred[name+'B']
        info[name].update(disagree=sum(x!=y for x,y in zip(a,b)),stable_joint=sum(x==y==r['gold'] for x,y,r in zip(a,b,rr)),
                          stable_pairs=sum(a[i]==b[i]==rr[i]['gold'] and a[i+1]==b[i+1]==rr[i+1]['gold'] for i in range(0,192,2)))
    pred['e5']=[corrected(r,e5[i//2]) for i,r in enumerate(rr)]
    pred['lexical']=[corrected(r,lexicon(r['text'])) for r in rr]
    for k in controls(rr[0]):pred[k]=[controls(r)[k] for r in rr]
    results={k:score(rr,v) for k,v in pred.items()}
    assert results['fixed_hold']['pairs']==32 and results['nearest']['pairs']==results['oracle_accept']['pairs']==0
    assert all(results[k]['joint']==2*results[k]['pairs'] for k in ('lexical','e5'))
    sample=np.random.default_rng(20261219).integers(0,16,size=(10000,16))
    def stats(x):
        x=np.array(x);p=x[sample].sum(axis=1)*100/96
        loo=(x.sum()-x)*100/90
        return [round(float(y),3) for y in [100*x.sum()/96,*np.percentile(p,[2.5,97.5]),loo.min(),loo.max()]]
    for r in results.values():r['pct_ci_loo']=stats(r['family'])
    diff={a+' minus '+b:stats(np.array(results[a]['family'])-results[b]['family']) for a,b in [('largeA','smallA'),('largeB','largeA'),('smallB','smallA'),('e5','lexical')]}
    return dict(runs=info,methods=results,deltas=diff),rr,pred

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    report,_,_=summary()
    if '--write' in sys.argv:(HERE/'scores.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    assert report==read(HERE/'scores.json')
    print('Replayed both checkpoints and all controls across 16 families.')
