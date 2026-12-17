"""Replay the closed journal. The test key is opened only after policy verification."""
import csv, json, math, random
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean, median
import numpy as np
from tracecheck.router import MODES, order_at, prompt
from tracecheck.exact import verify, Trace, METHODS
from tracecheck.reference import partition
from tracecheck.portable import recommend
from studies.freeze import digest, sha, dump, SEED
from studies.policy import winner, aggregate, accepts, calibrate, curve
from studies.lexicon import lexicon

ROOT=Path('studies')
DEST=Path('reports')
SIZES=('small','large')
ARMS=('lexical','portable','small_first','small','large_first','large')

def read(path):
    return json.loads(Path(path).read_text())

def unpack():
    events=[json.loads(line) for line in (ROOT/'run.jsonl').read_text().splitlines()]
    if not events or events[-1]['kind']!='closed':
        raise RuntimeError('No complete study. Do not score a partial run.')
    meta=read(ROOT/'commit.json')
    assert events[0]['commit']==sha(ROOT/'commit.json')
    for f,h in meta['source'].items():assert sha(f)==h
    texts={k:read(ROOT/(k+'.json')) for k in ('cal','test')}
    assert all(meta['inputs'][k]==digest(v) for k,v in texts.items())
    items={c['id']:c['text'] for cases in texts.values() for c in cases}
    raw={}; requested=set();calibrated=False
    for event in events[1:-1]:
        if event['kind']=='calibrated':
            assert not calibrated and event['sha']==sha(ROOT/'thresholds.json') and len(raw)==800
            calibrated=True
            continue
        key=event['key'];split,size,cid,o=key.split('.')
        assert (split=='test')==calibrated
        if event['kind']=='start_call':
            assert key not in requested and event['prompt']==digest(prompt(items[cid],order_at(int(o))))
            requested.add(key)
        else:
            assert event['kind']=='answer' and key not in raw and key in requested
            assert event['order']==int(o)
            raw[key]={k:v for k,v in event.items() if k not in ('utc','key','kind')}
    assert calibrated and len(raw)==len(requested)==meta['cap']==events[-1]['total']
    expected=[f"{k}.{size}.{q['id']}.{o}" for k in texts for size in SIZES for q in texts[k] for o in range(5)]
    assert set(raw)==set(expected)
    def group(split,size,cid):
        return [raw[f'{split}.{size}.{cid}.{i}'] for i in range(5)]
    cal=read(ROOT/'cal_key.json')
    assert digest(cal)==meta['answers']['cal']
    policies=read(ROOT/'thresholds.json')
    for size in SIZES:
        entries=[(aggregate(group('cal',size,cid)),c['mode']) for cid,c in cal.items()]
        assert calibrate(entries)==policies[size]
    test=read(ROOT/'test_key.json')
    assert digest(test)==meta['answers']['test']
    assert not {c['family'] for c in cal.values()} & {c['family'] for c in test.values()}
    assert len({c['family'] for c in test.values()})==32
    timing={}
    for size in SIZES:
        ev=[r for k,r in raw.items() if k.split('.')[1]==size]
        times=[r['seconds'] for r in ev if 'seconds' in r]
        timing[size]=dict(calls=len(ev),seconds=sum(times),median=median(times) if times else None,
                          p95=float(np.percentile(times,95)) if times else None,
                          tokens=sum(r.get('tokens',0) for r in ev),failed=len(ev)-len(times))
    return texts['test'],test,group,policies,dict(wall=events[-1]['utc']-events[0]['utc'],
        peak=events[-1]['peak_rss'],by_size=timing,journal=sha(ROOT/'run.jsonl'))

def paired(values):
    f=np.array(values,dtype=float)*100
    n=len(f)
    idx=np.random.default_rng(SEED).integers(0,n,(10000,n))
    lo,hi=np.percentile(f[idx].mean(axis=1),[2.5,97.5])
    loo=(f.sum()-f)/(n-1)
    return dict(estimate=float(f.mean()),interval=[float(lo),float(hi)],loo=[float(loo.min()),float(loo.max())])

def transcript(texts,labels,group,policies):
    m=read('tracecheck/portable.json')
    cases=[]
    for q in texts:
        key=q['id']
        r={**q,**labels[key]}
        r['lexical']=lexicon(q['text'])
        r['portable']=recommend(q['text'],m)['label']
        for size in SIZES:
            rows=group('test',size,key)
            merged=aggregate(rows)
            r[size]=merged['label']
            r[size+'_first']=winner(rows[0]['prob']) if 'prob' in rows[0] else 'failure'
            r[size+'_detail']=dict(**merged,accept=accepts(merged,policies[size]['cut']),
                    choices=[winner(v['prob']) if 'prob' in v else 'failure' for v in rows],
                    orders=[v.get('prob') for v in rows],
                    tokens=sum(v.get('tokens',0) for v in rows),seconds=sum(v.get('seconds',0) for v in rows))
        cases.append(r)
    return cases

def measurements(family):
    rng=random.Random(SEED+family)
    t=[0]
    for _ in range(6):t.append(t[-1]+rng.randint(1,7))
    return dict(time=t,signal=[x+family for x in [-2,1,2,6,0,9,1]],band=[family,family+3],unit='s')

def endpoints(rows):
    results=[]
    for r in rows:
        obj=measurements(r['family'])
        trace=Trace.read(obj)
        mode=r['mode'];defined=mode in METHODS
        target=mode if defined else 'hold'
        expected=list(partition(trace.time,trace.signal,trace.low,trace.high,target))
        seconds=sum((b-a for _,a,b in expected),Q(0))
        for valid in (True,False):
            v=seconds if valid else seconds+Q(1,7)
            reference=('supported' if valid else 'contradicted') if defined else (
                'clarify' if mode=='ambiguous' else 'outside_scope')
            for arm in (*ARMS,'small_select','large_select'):
                cutoff=arm.endswith('_select')
                base=arm.split('_select')[0]
                selected=r[base]
                if cutoff and not r[base+'_detail']['accept']:selected='defer'
                verdict='defer'
                if selected in MODES:
                    output=verify(dict(trace=obj,method=selected,claim={'value':str(v),'unit':'s'}))
                    verdict=output['verdict']
                    if selected==mode and defined:
                        evidence=output['alternatives'][mode]
                        assert evidence['duration']==str(seconds)
                        assert evidence['evidence']==[[i,str(a),str(b)] for i,a,b in expected]
                results.append(dict(id=r['id'],family=r['family'],language=r['language'],arm=arm,
                    convention=mode,claimed=str(v),reference=reference,selected=selected,verdict=verdict,
                    exact=int(selected==mode and verdict==reference)))
    stats={}
    for arm in (*ARMS,'small_select','large_select'):
        part=[p for p in results if p['arm']==arm]
        counts=Counter((p['reference'],p['verdict']) for p in part)
        stats[arm]=dict(total=len(part),complete=sum(x['exact'] for x in part),
            complete_defined=sum(x['exact'] for x in part if x['convention'] in METHODS),
            false_alarm=counts['supported','contradicted'],false_accept=counts['contradicted','supported'],
            detected=counts['contradicted','contradicted'],danger=sum(p['convention'] not in METHODS and
                  p['verdict'] in ('supported','contradicted') for p in part),
            deferred=sum(p['verdict']=='defer' for p in part),
            decision=sum(p['verdict'] in ('supported','contradicted') for p in part))
    return stats,results

def summarise(rows,policies):
    families=sorted({r['family'] for r in rows})
    assert len(families)==32 and len(rows)==320
    def avg_metric(fn,lang=None):
        return np.array([mean(fn(r) for r in rows if r['family']==f and (not lang or r['language']==lang)) for f in families])
    def accuracy(a,lang=None):return avg_metric(lambda r:int(r[a]==r['mode']),lang)
    table={}
    family_rows=[dict(family=f) for f in families]
    for arm in ARMS:
        confusion={m:dict(Counter(r[arm] for r in rows if r['mode']==m)) for m in MODES}
        for bucket in confusion.values():assert sum(bucket.values())==64
        acc=accuracy(arm)
        for obj,value in zip(family_rows,acc):obj[arm]=float(value)
        table[arm]=dict(accuracy=paired(acc),correct=sum(r[arm]==r['mode'] for r in rows),confusion=confusion,
            language={l:sum(r[arm]==r['mode'] for r in rows if r['language']==l) for l in ['en','pt']},
            language_delta=paired(accuracy(arm,'en')-accuracy(arm,'pt')))
    delta={'large-small':paired(accuracy('large')-accuracy('small'))}
    for size in SIZES:
        detail=size+'_detail'
        entries=[(r[detail],r['mode']) for r in rows]
        metrics=table[size]
        delta[size+'-first']=paired(accuracy(size)-accuracy(size+'_first'))
        metrics['cut']=policies[size]['cut']
        metrics['curve']=curve(entries)
        metrics['policy']=next(p for p in metrics['curve'] if p['cut']==metrics['cut'])
        metrics['changes']=sum(e['unstable'] is True for e,y in entries)
        metrics['failures']=sum(e['unstable'] is None for e,y in entries)
        metrics['shift']=paired(avg_metric(lambda r:int(r[detail]['unstable'] is True)))
        metrics['order_correct']=[sum(e['choices'][i]==y for e,y in entries) for i in range(5)]
        scores=[(e['probs'],MODES.index(y)) for e,y in entries if e['label']!='failure']
        metrics['brier']=mean(sum((v-int(i==y))**2 for i,v in enumerate(p)) for p,y in scores) if scores else None
        metrics['nll']=mean(-math.log(max(1e-12,p[y])) for p,y in scores) if scores else None
        metrics['median_five']=median(e['seconds'] for e,y in entries)
        metrics['p95_five']=float(np.percentile([e['seconds'] for e,y in entries],95))
    return table,delta,family_rows

def write_csv(name,data):
    with open(DEST/name,'w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=data[0].keys());writer.writeheader();writer.writerows(data)
def run():
    texts,labels,group,policies,run=unpack()
    rows=transcript(texts,labels,group,policies)
    table,delta,byfamily=summarise(rows,policies)
    numerics,decisions=endpoints(rows)
    out=dict(arms=table,deltas=delta,numerical=numerics,run=run)
    (DEST/'metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    (DEST/'benchmark.json').write_text(dump(dict(**out,cases=rows))+'\n')
    write_csv('families.csv',byfamily);write_csv('decisions.csv',decisions)
    write_csv('instructions.csv',[{k:v for k,v in row.items() if not k.endswith('_detail')} for row in rows])
    print(delta)
    for k in table:print(k,table[k]['correct'],table[k].get('policy'),numerics[k]['complete_defined'])
if __name__=='__main__':run()
