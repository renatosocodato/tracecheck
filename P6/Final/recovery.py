"""Append-only reconciliation. Keep both historical coverage and post hoc results."""
import json,os
from statistics import median,mean
from pathlib import Path
from complete import root,read,original,tasks,sha,texts,digest,MODES,order_at
from studies.policy import winner,aggregate,normalize
from studies.score import transcript,summarise,endpoints,paired

def reconcile():
    seal=json.loads(Path('seal.json').read_text())
    for f,h in seal['files'].items():assert sha(Path(f))==h
    controls,missing=tasks()
    assert controls==seal['controls'] and missing==seal['missing']
    old=original()
    lines=Path('results/new.jsonl').read_text().splitlines()
    new={r['key']:r for r in map(json.loads,lines)}
    assert len(new)==len(lines) and set(new)==set(controls+missing)
    matches=sum(winner(new[k]['prob'])==winner(old[k]['prob']) for k in controls)
    data=new|old
    key=read('studies/test_key.json')
    assert digest(key)==read('studies/commit.json')['answers']['test']
    policies=read('studies/thresholds.json')
    cfg=read('retrieval/commit.json')
    def group(split,size,c):
        return [data[f'{split}.{size}.{c}.{i}'] for i in range(5)]
    out=dict(controls=matches,control_n=len(controls),merged_status='post hoc' if matches==len(controls) else 'diagnostic only',
             supplemental=dict(tokens=sum(r['tokens'] for r in new.values()),seconds=sum(r['seconds'] for r in new.values())))
    cwd=Path.cwd()
    try:
        cases=read('studies/test.json')
        os.chdir(root)
        rows=transcript(cases,key,group,policies)
        arms,deltas,families=summarise(rows,policies)
        numerics,_=endpoints(rows)
    finally:os.chdir(cwd)
    out.update(arms=arms,deltas=deltas,numerical=numerics,original={},retrieval={})
    for s in ['small','large']:
        full=[r for r in rows if all(f"test.{s}.{r['id']}.{i}" in old for i in range(5))]
        correct=sum(r[s]==r['mode'] for r in full)
        out['original'][s]=dict(complete=len(full),correct=correct,possible_correct=[correct,correct+320-len(full)])
        arms[s]['tokens']=sum(r[s+'_detail']['tokens'] for r in rows)
        arms[s]['seconds']=sum(r[s+'_detail']['seconds'] for r in rows)
        paired_ids=[c for c in cfg['items'] if all(f'{s}.{c}.{p}' in old for p in ['nearest','control'])]
        result=dict(original_pairs=len(paired_ids))
        by={}
        for p in ['nearest','control']:
            groupdata={c:data[f'{s}.{c}.{p}'] for c in cfg['items']}
            for c,r in groupdata.items():
                m=dict(zip(order_at(read_routes[c]['rotation']),normalize(r['logits'])))
                assert r['prob']==[m[v] for v in MODES]
            pred={c:winner(r['prob']) for c,r in groupdata.items()}
            ok=by[p]={c:int(v==key[c]['mode']) for c,v in pred.items()}
            n=sum(ok[c] for c in paired_ids)
            result[p]=dict(original_correct=n,possible_correct=[n,n+240-len(paired_ids)],correct=sum(ok.values()),
                language={l:sum(ok[c] for c in ok if key[c]['language']==l) for l in ['en','pt']},
                confusion={a:{b:sum(key[c]['mode']==a and pred[c]==b for c in pred) for b in MODES} for a in MODES},
                unsafe=sum(key[c]['mode'] in MODES[3:] and pred[c] in MODES[:3] for c in pred),
                tokens=sum(r['tokens'] for r in groupdata.values()),median_s=median(r['seconds'] for r in groupdata.values()),
                seconds=sum(r['seconds'] for r in groupdata.values()))
        result['delta']=paired([mean(by['nearest'][c]-by['control'][c] for c in cfg['items'] if key[c]['family']==f) for f in cfg['families']])
        out['retrieval'][s]=result
    Path('results/recovery.json').write_text(json.dumps(out,indent=2)+'\n')
    print(matches,deltas['large-small'],out['retrieval']['large']['delta'])
read_routes=read('retrieval/routes.json')['cases']
if __name__=='__main__':reconcile()
