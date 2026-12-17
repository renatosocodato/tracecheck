from frontier.agents import *
from agents_run import verify_files
from studies.score import paired
from studies.freeze import dump
from statistics import mean,median
read=lambda p:json.loads(Path(p).read_text())
def gold(c,mode):
    if mode in MODES[3:]:return Answer(mode,'defer')
    t=Trace.read(c.trace)
    v=sum((b-a for _,a,b in partition(t.time,t.signal,t.low,t.high,mode)),Fraction())
    return Answer(mode,'supported' if v==Fraction(c.value) else 'contradicted')
def score():
    verify_files()
    labels=read('../Lab/studies/test_key.json')
    log=Path('results/agents.jsonl').read_text().splitlines()
    calls={(r['uid'],r['role']):r for r in map(json.loads,log)}
    assert len(log)==len(calls)==1600
    rows=[]
    for obj in read('inputs.json'):
        c=Claim(**obj);k=c.uid
        a={r:Answer(**calls[k,r]['answer']) for r in ROLES}
        for role in ROLES:
            _,menu=request(c,role,a['first'])
            probs=normalize(calls[k,role]['logits'])
            assert a[role]==menu[probs.index(max(probs))]
        actions,q=resolve(c,a)
        truth=gold(c,labels[k]['mode'])
        rows.append(dict(uid=k,**labels[k],question=q,gold=label(truth),
                         answers={i:label(v) for i,v in actions.items()},
                         correct={i:int(v==truth) for i,v in actions.items()}))
    assert len({r['uid'] for r in rows})==320
    def diff(a,b=None):
        return paired([mean(r['correct'][a]-(r['correct'][b] if b else 0) for r in rows if r['family']==f)
                       for f in sorted({r['family'] for r in rows})])
    costs={'first':['first'],'consensus':['first','blind'],'verified':['first','critic'],'active':['first','blind','critic']}
    report={}
    for arm in actions:
        used=costs.get(arm,['first',arm])
        times=[sum(calls[r['uid'],s]['seconds'] for s in used) for r in rows]
        ok=lambda r:r['correct'][arm]
        base=sum(r['correct']['first'] for r in rows)
        fix=sum(ok(r) and not r['correct']['first'] for r in rows)
        broken=sum(not ok(r) and r['correct']['first'] for r in rows)
        report[arm]=dict(correct=sum(map(ok,rows)),accuracy=diff(arm),vs_first=diff(arm,'first'),
            fixes=fix,breaks=broken,fix_rate=fix/(320-base),break_rate=broken/base,
            defined_correct=sum(ok(r) for r in rows if r['mode'] in MODES[:3]),
            deferred=sum(r['answers'][arm].endswith('defer') for r in rows),
            unsafe=sum(r['mode'] in MODES[3:] and not r['answers'][arm].endswith('defer') for r in rows),
            language={l:sum(ok(r) for r in rows if r['language']==l) for l in ['en','pt']},
            tokens=sum(calls[r['uid'],s]['tokens'] for r in rows for s in used),
            median_s=median(times),seconds=sum(times))
    out=dict(arms=report,questions=sum(r['question'] for r in rows),
             contrasts={a+'-'+b:diff(a,b) for a,b in [('critic','placebo'),('critic','self'),('verified','critic'),('active','verified')]})
    Path('results/ablation.json').write_text(json.dumps(out,indent=2)+'\n')
    Path('results/decisions.json').write_text(dump(rows)+'\n')
    print({k:v['correct'] for k,v in report.items()},out['questions'])
if __name__=='__main__':score()
