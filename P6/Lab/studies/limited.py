"""Descriptive recovery after the deadline. No extrapolation to unavailable trials."""
from studies.score import *
from retrieval.embed import train
import time,fcntl
def read_limited():
    with open(ROOT/'run.jsonl') as stream:
        fcntl.flock(stream,fcntl.LOCK_SH|fcntl.LOCK_NB)
        events=[json.loads(line) for line in stream]
    meta=read(ROOT/'commit.json')
    assert time.time()>=meta['deadline'] or events[-1]['kind']=='closed'
    assert events[0]['commit']==sha(ROOT/'commit.json')
    for f,h in meta['source'].items():assert sha(f)==h
    texts={k:read(ROOT/(k+'.json')) for k in ('cal','test')}
    assert all(meta['inputs'][k]==digest(v) for k,v in texts.items())
    items={c['id']:c['text'] for cases in texts.values() for c in cases}
    raw={}; requested=set();calibrated=False
    for event in events[1:]:
        if event['kind']=='closed':continue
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
    assert calibrated and len(raw)<=len(requested)<=meta['cap']
    def group(split,size,cid):
        return [raw.get(f'{split}.{size}.{cid}.{i}',{'order':i,'error':'absent'}) for i in range(5)]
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
    return texts,test,cal,group,policies,dict(wall=events[-1]['utc']-events[0]['utc'],
        attempted=len(requested),unstarted=meta['cap']-len(requested),by_size=timing,journal=sha(ROOT/'run.jsonl'))

def main():
    texts,test,cal,group,policies,run=read_limited()
    rows=transcript(texts['test'],test,group,policies)
    retrieval=read('retrieval/routes.json')
    assert retrieval['sha']==sha('retrieval/vectors.npy')
    vectors=np.load('retrieval/vectors.npy',allow_pickle=False)
    check=train(texts['cal'],texts['test'],cal,vectors[:80],vectors[80:])
    assert check['cut']==retrieval['cut']
    for r in rows:
        dense=retrieval['cases'][r['id']]
        assert check['cases'][r['id']]['label']==dense['label']
        r.update(dense=dense['label'],neighbour=dense['neighbour'],auto=dense['accepted'],
                 match=next(q['text'] for q in texts['cal'] if q['id']==dense['nearest'][dense['label']]))
    summary={}
    for arm in [*ARMS,'neighbour','dense']:
        part=[r for r in rows if r[arm]!='failure']
        buckets={m:dict(Counter(r[arm] for r in part if r['mode']==m)) for m in MODES}
        summary[arm]=dict(n=len(part),correct=sum(r[arm]==r['mode'] for r in part),confusion=buckets,
                          languages={l:[sum(r[arm]==r['mode'] for r in part if r['language']==l),sum(r['language']==l for r in part)] for l in ['en','pt']})
        if len(part)==320:
            summary[arm]['estimate']=paired([mean(int(r[arm]==r['mode']) for r in rows if r['family']==f) for f in sorted(set(r['family'] for r in rows))])
        if arm in SIZES:
            ent=[(r[arm+'_detail'],r['mode']) for r in part]
            summary[arm].update(changed=sum(v['unstable'] for v,k in ent),cut=policies[arm]['cut'],curve=curve(ent),
                order_correct=[sum(v['choices'][i]==y for v,y in ent) for i in range(5)],
                nll=mean(-math.log(max(1e-12,v['probs'][MODES.index(y)])) for v,y in ent) if ent else None,
                brier=mean(sum((s-int(m==y))**2 for m,s in zip(MODES,v['probs'])) for v,y in ent) if ent else None)
    automatic=[r for r in rows if r['auto']]
    summary['dense'].update(accepted=len(automatic),wrong=sum(r['dense']!=r['mode'] for r in automatic),
        unsafe=sum(r['mode'] not in METHODS for r in automatic),cut=retrieval['cut'])
    import studies.score as core
    core.ARMS=('lexical','portable','small_first','small','neighbour','dense')
    for r in rows:r['large_detail']['accept']=False if r['large']=='failure' else r['large_detail']['accept']
    numeric,decisions=endpoints(rows)
    del numeric['large_select']
    decisions=[x for x in decisions if x['arm']!='large_select']
    # Selective dense decisions are distinct from semantic classifications.
    subset=[dict(r,small=r['dense'],small_detail={'accept':r['auto']}) for r in rows]
    dense,ds=endpoints(subset)
    numeric['dense_select']=dense['small_select']
    decisions.extend(dict(x,arm='dense_select') for x in ds if x['arm']=='small_select')
    families=sorted(set(r['family'] for r in rows))
    contrast=paired([mean(int(r['dense']==r['mode'])-int(r['portable']==r['mode']) for r in rows if r['family']==f) for f in families])
    out=dict(arms=summary,run=run,numerical=numeric,dense_minus_portable=contrast)
    (DEST/'metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    (DEST/'benchmark.json').write_text(dump(dict(**out,cases=rows))+'\n')
    write_csv('decisions.csv',decisions)
    write_csv('instructions.csv',[{k:v for k,v in row.items() if not k.endswith('_detail')} for row in rows])
    print(run)
    for k,v in summary.items():print(k,v['correct'],v['n'],v.get('changed'))
    print(summary['dense'],contrast)
if __name__=='__main__':main()
